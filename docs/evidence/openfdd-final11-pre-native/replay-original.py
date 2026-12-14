"""Independent original-source SQL oracle after frozen SI inputs/manual contracts."""

from pathlib import Path
import csv
import json
import hashlib
import importlib.util
import psycopg
from psycopg import sql

R = Path("/tmp/oba-c3-ahu-remaining-20261214")
U = Path("/tmp/oba-openfdd-render-16b34032")
freeze = Path("/tmp/oba-c3-final11-expanded-input-freeze-20261214.json")
assert (
    hashlib.sha256(freeze.read_bytes()).hexdigest()
    == "60e1ece18e4cec86786cb12daa6f298c66080aa611eeec71277b2034133264fb"
)
for path, sha in json.loads(freeze.read_text())["files"].items():
    assert hashlib.sha256((R / path).read_bytes()).hexdigest() == sha, path
bundle = U / "render-bundle-manifest.json"
assert (
    hashlib.sha256(bundle.read_bytes()).hexdigest()
    == "532aebce790a0ba87491154d27be91be8e4cc96dc2b39bcea3dfc19908e42bf0"
)
for path, sha in json.loads(bundle.read_text())["files"].items():
    assert hashlib.sha256((U / path).read_bytes()).hexdigest() == sha, path
p = U / "sql/fdd/render_rule.py"
spec = importlib.util.spec_from_file_location("original_renderer", p)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
registry = json.loads((R / "spec/profiles/openfdd-postgres-16b34032-v1/registry.json").read_text())
all_results = []


def wire(value, adapter):
    if value is None:
        return None
    if adapter == "multiply1000":
        return value * 1000.0
    if adapter == "divide60":
        return value / 60.0
    assert adapter == "identity", adapter
    return value


with psycopg.connect("postgresql://acedrew@127.0.0.1:55432/postgres") as connection:
    connection.execute("SET client_encoding TO 'UTF8'")
    connection.execute("SET TIME ZONE 'UTC'")
    version = connection.execute("SELECT version()").fetchone()[0]
    for number in range(5, 16):
        directory = R / f"rules/openfdd/fc{number}"
        card = json.loads((directory / "card.yaml").read_text())
        profile = next(x for x in registry["rules"] if x["cardId"] == card["id"])
        roles = [r["name"] for r in card["roles"]["required"] + card["roles"]["optional"]]
        hand = {
            x["id"]: x
            for x in json.loads((directory / "input-contracts.json").read_text())["cases"]
        }
        for contract in directory.glob("vectors/*/hand-contract.json"):
            value = json.loads(contract.read_text())
            assert value["id"] not in hand
            hand[value["id"]] = value
        connection.execute(
            sql.SQL(
                "CREATE TEMP TABLE history(equipment_id text,timestamp_utc timestamptz,{})"
            ).format(
                sql.SQL(",").join(
                    sql.SQL("{} double precision").format(sql.Identifier(x)) for x in roles
                )
            )
        )
        rule_results = []
        for path in sorted(directory.glob("vectors/*/case.json")):
            case = json.loads(path.read_text())
            overrides = {}
            for name, value in case["params"].items():
                meta = profile["parameters"][name]
                overrides[meta["wireKey"]] = wire(value, meta["adapter"])
            query = module.render(
                profile["sourceRuleId"],
                poll_seconds=case.get("pollSeconds") or 300,
                overrides=overrides,
            )
            connection.execute("TRUNCATE history")
            with (path.parent / "input.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            values = []
            for row in rows:
                cells = []
                for role in roles:
                    value = float(row[role]) if row[role] else None
                    cells.append(wire(value, profile["operands"]["wire." + role]["adapter"]))
                values.append(["source-original-oracle", row["timestamp_utc"], *cells])
            if values:
                with connection.cursor() as cursor:
                    cursor.executemany(
                        sql.SQL("INSERT INTO history VALUES({})").format(
                            sql.SQL(",").join(sql.Placeholder() for _ in range(len(roles) + 2))
                        ),
                        values,
                    )
            cursor = connection.execute(query)
            data = cursor.fetchall()
            names = [x.name for x in cursor.description]
            summary = None
            if data:
                record = dict(zip(names, data[0], strict=True))
                summary = {
                    a: None if record[b] is None else format(record[b], "f")
                    for a, b in [
                        ("faultHours", "fault_hours"),
                        ("coveredHours", "covered_hours"),
                        ("activeHours", "active_hours"),
                        ("faultPercent", "fault_pct"),
                    ]
                }
            old = "final AS (\n  SELECT\n    equipment_id,\n    held_seconds,"
            new = "final AS (\n  SELECT\n    equipment_id,\n    timestamp_utc,\n    raw_fault,\n    held_seconds,"
            assert query.count(old) == 1
            prefix = query.replace(old, new).split("\nSELECT\n  f.equipment_id,", 1)[0]
            flags = connection.execute(
                prefix + "\nSELECT raw_fault,confirmed FROM final ORDER BY timestamp_utc;"
            ).fetchall()
            raw = [bool(x[0]) for x in flags]
            confirmed = [bool(x[1]) for x in flags]
            assert raw == hand[case["id"]]["handRaw"], (
                number,
                case["id"],
                raw,
                hand[case["id"]]["handRaw"],
            )
            totals = connection.execute(
                prefix
                + "\nSELECT SUM(held_seconds),SUM(CASE WHEN proof_active=1 THEN held_seconds ELSE 0.0 END),SUM(CASE WHEN confirmed=1 THEN held_seconds ELSE 0.0 END),(SELECT MAX(cov_pct)FROM cov),(SELECT MAX(no_run_proof)FROM rp)FROM final;"
            ).fetchone()
            held, active, fault, cov, no_proof = totals
            if not rows:
                common = {
                    "status": "not_assessed",
                    "reason": "no_data",
                    "faultSeconds": 0,
                    "coveredSeconds": 0,
                    "activeSeconds": 0,
                }
            elif no_proof == 1:
                common = {
                    "status": "not_assessed",
                    "reason": "source_no_run_proof",
                    "faultSeconds": 0,
                    "coveredSeconds": 0,
                    "activeSeconds": 0,
                }
            else:
                effective = 0 if cov < 5 else fault
                if cov < 5:
                    status, reason = "not_assessed", "source_insufficient_running_samples"
                elif active <= 0:
                    status, reason = "not_assessed", "no_active_time"
                else:
                    status, reason = ("fault" if effective > 0 else "pass"), None
                common = {
                    "status": status,
                    "reason": reason,
                    "faultSeconds": float(effective),
                    "coveredSeconds": float(held),
                    "activeSeconds": float(active),
                }
            expected = {
                "profileId": "openfdd-postgres-16b34032-v1",
                "raw": raw,
                "confirmed": confirmed,
                "summary": common,
                "sourceSummary": summary,
            }
            rule_results.append(
                {
                    "id": case["id"],
                    "expected": expected,
                    "originalRenderedSqlSha256": hashlib.sha256(query.encode()).hexdigest(),
                    "admittedWireOverrides": overrides,
                    "manualRawContractMatches": True,
                    "originalSourceTotalsBeforeHours": {
                        "heldSeconds": str(held),
                        "activeSeconds": str(active),
                        "internalConfirmedHeldSeconds": str(fault),
                        "runningSamplePercent": str(cov),
                        "globalNoRunProof": no_proof,
                    },
                }
            )
        connection.execute("DROP TABLE history")
        print(profile["sourceRuleId"], len(rule_results), "manual raw contracts match original SQL")
        all_results.append(
            {"cardId": card["id"], "sourceRuleId": profile["sourceRuleId"], "cases": rule_results}
        )
    connection.rollback()
output = {
    "scope": "Independent exact pinned originalSQL oracle after frozen SI inputs/manual raw contracts; explicit one-way SI-to-wire operations, no new OBA fault kernel/private production codec/numerical AST",
    "inputFreezeSha256": hashlib.sha256(freeze.read_bytes()).hexdigest(),
    "sourceBundleSha256": hashlib.sha256(bundle.read_bytes()).hexdigest(),
    "postgres": version,
    "rules": all_results,
}
p = Path("/tmp/oba-c3-final11-original-oracle-observations-20261214.json")
p.write_text(json.dumps(output, indent=2) + "\n")
print("OBSERVATIONS", hashlib.sha256(p.read_bytes()).hexdigest())
