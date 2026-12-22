"""Reject dialect-specific syntax and execute the same vectors on both engines."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DENIED = {
    "QUALIFY": "use a subquery for portable window filtering",
    "IFF": "use CASE",
    "DATE_DIFF": "subtract extracted UTC epoch seconds",
    "TIMESTAMPDIFF": "subtract extracted UTC epoch seconds",
    "ASOF": "use an explicit interval join",
}


def preflight(dsn):
    """Use the evaluator's exact runtime gate before starting any vector campaign."""
    from packages.sql.source_transport.native import connect

    with connect("postgres", dsn):
        pass
    print("PostgreSQL qualification runtime: 17.12 / UTF8 / C / C", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dsn", default=os.environ.get("OBA_POSTGRES_DSN"))
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--change-plan", type=Path)
    args = parser.parse_args()
    errors = []
    for path in (ROOT / "packages/sql").rglob("*.sql"):
        sql = re.sub(r"--[^\n]*", "", path.read_text())
        for token, reason in DENIED.items():
            if re.search(rf"\b{token}\b", sql, re.I):
                errors.append(f"{path.relative_to(ROOT)}: {token}: {reason}")
    if errors:
        print("\n".join(errors))
        return 1
    if not args.dsn:
        parser.error("both-engine verification requires --dsn or OBA_POSTGRES_DSN")
    preflight(args.dsn)
    if args.preflight_only:
        return 0
    for engine in ("duckdb", "postgres"):
        command = [
            sys.executable,
            "-m",
            "conformance.incremental",
            "--language",
            "sql",
            "--out",
            f"conformance/results/sql-{engine}.json",
            "--",
            "python",
            "packages/sql/harness/run.py",
            "--engine",
            engine,
            "--rules",
            "{rule}",
            "--out",
            "{out}",
        ]
        if engine == "postgres":
            command += ["--dsn", args.dsn]
        if args.change_plan:
            # Options for the evidence orchestrator precede its native argv boundary.
            position = command.index("--")
            command[position:position] = ["--change-plan", str(args.change_plan)]
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
