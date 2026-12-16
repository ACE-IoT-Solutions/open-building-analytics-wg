"""Read-only original rendered-query/literal witnesses; no oracle writer execution."""

import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import sys
from typing import LiteralString, cast

import psycopg

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packages.sql.source_screening import binding, source, transport  # noqa: E402 - source tooling bootstrap


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cards", type=Path, required=True)
    parser.add_argument("--dsn", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    archive_path = (
        ROOT
        / "docs/evidence/source-screening-portable-custody-20261216/_generated/original-checkpoint.tar.gz"
    )
    observed, audit = [], []
    with tarfile.open(archive_path) as archive:

        def rows(name):
            stream = archive.extractfile(
                "docs/evidence/openfdd-ahu-six-pre-native/_generated/" + name + "/actual.jsonl"
            )
            assert stream is not None
            return [json.loads(line) for line in stream.read().splitlines()]

        for lane in ["original-sql-replay", "edge-source-replay", "optional-command-source-replay"]:
            observed.extend(rows(lane))
        audit = rows("renderer-audit")
    by_key = {(r["ruleId"], r["caseId"]): r for r in observed}
    assert len(by_key) == len(observed) == 163
    fixture_index = json.loads(
        (ROOT / "docs/evidence/source-screening-native-admission/fixture-custody.json").read_bytes()
    )
    query_results = []
    for record in fixture_index["fixtures"]:
        if record["category"] != "original":
            continue
        case = json.loads((ROOT / record["path"] / "case.json").read_bytes())
        rule = binding.available(record["ruleId"], args.cards)
        overrides, poll = transport.parameters(
            rule, {**case["params"], "pollSeconds": case["pollSeconds"]}
        )
        query, literals = source.render(rule, overrides, poll)
        frozen = by_key[(rule["sourceRuleId"], record["caseId"])]
        assert hashlib.sha256(query.encode()).hexdigest() == frozen["querySha256"]
        assert literals == frozen["wire"]["resolvedUsedLiterals"]
        _, _, proof = source.projection(query, literals, rule)
        assert proof["originalCTEsPreservedExceptPassthrough"] is True
        query_results.append(
            dict(
                ruleId=record["ruleId"],
                caseId=record["caseId"],
                originalQueryBytesAndLiteralsExact=True,
            )
        )
    rules = {
        binding.available(rule_id, args.cards)["sourceRuleId"]: binding.available(
            rule_id, args.cards
        )
        for rule_id in binding.IDS
    }
    type_results = []
    database = psycopg.connect(args.dsn)
    try:
        assert database.info.server_version == 170012
        database.execute("SET LOCAL client_encoding TO 'UTF8'")
        database.execute("SET LOCAL TIME ZONE 'UTC'")
        for record in audit:
            if "literalText" not in record:
                continue
            rule = rules[record["ruleId"]]
            _, literals = source.render(rule, {record["key"]: record["wireValue"]}, 300)
            placeholder = next(
                p["sqlPlaceholder"]
                for p in rule["wireParameters"]
                if p["sourceWireKey"] == record["key"]
            )
            actual = literals[placeholder]
            assert actual == record["literalText"], record
            row = database.execute(
                cast(LiteralString, "SELECT pg_typeof(" + actual + ")::text")
            ).fetchone()
            assert row is not None
            pg_type = row[0]
            if "postgresLiteralType" in record:
                assert pg_type == record["postgresLiteralType"], record
            type_results.append(
                dict(
                    ruleId=record["ruleId"],
                    wireKey=record["key"],
                    control=record["control"],
                    literal=actual,
                    pgType=pg_type,
                    frozenTypePresent="postgresLiteralType" in record,
                )
            )
    finally:
        database.rollback()
        database.close()
    assert len(query_results) == 163 and len(type_results) == 51
    assert sum(r["frozenTypePresent"] for r in type_results) == 17
    args.out.write_text(
        json.dumps(dict(originalQueries=query_results, literalWitnesses=type_results), indent=2)
        + "\n"
    )
    print("Original163 rendered query byte/literal pins;51 literal texts/17 frozen PG kinds PASS")


if __name__ == "__main__":
    main()
