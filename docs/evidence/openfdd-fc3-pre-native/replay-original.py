"""Independent original-upstream oracle after frozen inputs; not an OBA implementation."""

from pathlib import Path
import csv
import json
import hashlib
import importlib.util
import psycopg
from psycopg import sql

R = Path("/tmp/oba-c3-ahu-remaining-20261214")
D = R / "rules/openfdd/fc3"
U = Path("/tmp/oba-openfdd-render-16b34032")
freeze = Path("/tmp/oba-c3-fc3-input-freeze-20261214.json")
assert (
    hashlib.sha256(freeze.read_bytes()).hexdigest()
    == "798873dc57919456569b5039a78ffb381b3f3f82fae27d4058335ac033ad9780"
)
for path, sha in json.loads(freeze.read_text())["files"].items():
    assert hashlib.sha256((R / path).read_bytes()).hexdigest() == sha
bundle = U / "render-bundle-manifest.json"
assert (
    hashlib.sha256(bundle.read_bytes()).hexdigest()
    == "532aebce790a0ba87491154d27be91be8e4cc96dc2b39bcea3dfc19908e42bf0"
)
for path, sha in json.loads(bundle.read_text())["files"].items():
    assert hashlib.sha256((U / path).read_bytes()).hexdigest() == sha
p = U / "sql/fdd/render_rule.py"
s = importlib.util.spec_from_file_location("original_renderer", p)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
card = json.loads((D / "card.yaml").read_text())
roles = [r["name"] for r in card["roles"]["required"] + card["roles"]["optional"]]
profile = next(
    x
    for x in json.loads(
        (R / "spec/profiles/openfdd-postgres-16b34032-v1/registry.json").read_text()
    )["rules"]
    if x["sourceRuleId"] == "FC3"
)
hand = {x["id"]: x for x in json.loads((D / "input-contracts.json").read_text())["cases"]}
results = []
with psycopg.connect("postgresql://acedrew@127.0.0.1:55432/postgres") as c:
    c.execute("SET client_encoding TO 'UTF8'")
    c.execute("SET TIME ZONE 'UTC'")
    version = c.execute("SELECT version()").fetchone()[0]
    c.execute(
        sql.SQL("CREATE TEMP TABLE history(equipment_id text,timestamp_utc timestamptz,{})").format(
            sql.SQL(",").join(
                sql.SQL("{} double precision").format(sql.Identifier(x)) for x in roles
            )
        )
    )
    for path in sorted(D.glob("vectors/*/case.json")):
        case = json.loads(path.read_text())
        overrides = {}
        for name, value in case["params"].items():
            meta = profile["parameters"][name]
            overrides[meta["wireKey"]] = value / 60 if meta["adapter"] == "divide60" else value
        query = m.render("FC3", poll_seconds=case.get("pollSeconds") or 300, overrides=overrides)
        c.execute("TRUNCATE history")
        with (path.parent / "input.csv").open() as f:
            rows = list(csv.DictReader(f))
        vals = [
            [
                "fc3-source-oracle",
                row["timestamp_utc"],
                *[float(row[x]) if row[x] else None for x in roles],
            ]
            for row in rows
        ]
        if vals:
            with c.cursor() as cur:
                cur.executemany(
                    sql.SQL("INSERT INTO history VALUES({})").format(
                        sql.SQL(",").join(sql.Placeholder() for _ in range(len(roles) + 2))
                    ),
                    vals,
                )
        cur = c.execute(query)
        data = cur.fetchall()
        names = [x.name for x in cur.description]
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
        rawrows = c.execute(
            prefix + "\nSELECT raw_fault,confirmed FROM final ORDER BY timestamp_utc;"
        ).fetchall()
        raw = [bool(x[0]) for x in rawrows]
        confirmed = [bool(x[1]) for x in rawrows]
        assert raw == hand[case["id"]]["handRaw"], (case["id"], raw, hand[case["id"]]["handRaw"])
        # Projection-only oracle: original final/flags/held/gates remain untouched.
        counters = c.execute(
            prefix
            + """\nSELECT SUM(held_seconds), SUM(CASE WHEN proof_active=1 THEN held_seconds ELSE 0.0 END), SUM(CASE WHEN confirmed=1 THEN held_seconds ELSE 0.0 END), (SELECT MAX(cov_pct)FROM cov), (SELECT MAX(no_run_proof)FROM rp) FROM final;"""
        ).fetchone()
        held, active, fault, cov, no_proof = counters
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
            effective_fault = 0 if cov < 5 else fault
            if cov < 5:
                status, reason = "not_assessed", "source_insufficient_running_samples"
            elif active <= 0:
                status, reason = "not_assessed", "no_active_time"
            else:
                status, reason = ("fault" if effective_fault > 0 else "pass"), None
            common = {
                "status": status,
                "reason": reason,
                "faultSeconds": float(effective_fault),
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
        results.append(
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
    c.rollback()
out = {
    "scope": "Independent pinned original Open-FDD FC3 SQL oracle; inputs and30manual raw contracts frozen first. No OBA fault kernel, numerical AST or private production codec.",
    "inputFreezeSha256": hashlib.sha256(freeze.read_bytes()).hexdigest(),
    "sourceBundleSha256": hashlib.sha256(bundle.read_bytes()).hexdigest(),
    "postgres": version,
    "cases": results,
}
p = Path("/tmp/oba-c3-fc3-original-oracle-observations-20261214.json")
p.write_text(json.dumps(out, indent=2) + "\n")
print(len(results), "original-source results; all manual raw discriminators match")
print(hashlib.sha256(p.read_bytes()).hexdigest())
