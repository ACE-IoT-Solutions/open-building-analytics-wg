"""Actual scoped SQL admission evidence; no expected writers or digest replacement."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from conformance.provenance import corpus_digest  # noqa: E402
from conformance.build_matrix import build_matrix, load_reports  # noqa: E402
from scripts.firstsix_sql_custody import SQL_PATHS  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dsn", required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    initial = corpus_digest(ROOT, "sql")
    results, runtime, seen = [], set(), set()
    for rule_id in SQL_PATHS:
        output = args.out / (rule_id[8:] + ".json")
        with output.with_suffix(".log").open("w") as log:
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "packages/sql/harness/run.py"),
                    "--rules",
                    rule_id,
                    "--engine",
                    "postgres",
                    "--dsn",
                    args.dsn,
                    "--out",
                    str(output),
                ],
                cwd=ROOT,
                env=dict(os.environ, PYTHONPATH=str(ROOT)),
                stdout=log,
                stderr=log,
                check=True,
            )
        report = json.loads(output.read_bytes())
        assert report["language"] == "sql" and report["engine"] == "postgres"
        assert report["corpusDigest"] == initial == corpus_digest(ROOT, "sql")
        expected = {
            json.loads(p.read_bytes())["id"]
            for p in (ROOT / "rules/openfdd" / rule_id[8:] / "vectors").glob("*/case.json")
        }
        assert {r["caseId"] for r in report["results"]} == expected
        for record in report["results"]:
            key = record["ruleId"], record["caseId"]
            assert record["ruleId"] == rule_id and key not in seen
            assert record["level"] == 2 and record["pass"] and not record["differences"]
            seen.add(key)
            runtime.add(record["runtimeVersion"])
            results.append(record)
    assert len(results) == len(seen) == 159
    assert runtime == {"PostgreSQL 17.12"}
    report = dict(language="sql", engine="postgres", corpusDigest=initial, results=results)
    combined = args.out / "sql-postgres-six.json"
    combined.write_text(json.dumps(report, indent=2) + "\n")
    loaded = load_reports([combined], ROOT)
    assert len(loaded) == 1 and not loaded[0]["_stale"]
    matrix = build_matrix(loaded, ROOT)
    rows = [r for r in matrix["rules"] if r["id"] in SQL_PATHS]
    assert len(rows) == 6
    for row in rows:
        cell = row["languages"]["sql"]
        assert cell["status"] == "verified"
        assert cell["casesPassed"] == cell["casesRequired"] > 0
        assert "PostgreSQL" in cell["reason"] and "DuckDB is unsupported" in cell["reason"]
    (args.out / "six-sql-matrix-cells.json").write_text(json.dumps(rows, indent=2) + "\n")
    assert corpus_digest(ROOT, "sql") == initial
    print(
        "PASS:159 actual PG17.12 results, identical fresh digest/runtime, unique cases, six verified SQL cells"
    )


if __name__ == "__main__":
    main()
