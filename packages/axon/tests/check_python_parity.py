"""Optional verification only: compare retained actual Axon outputs with the Python reference."""

import argparse
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.axon.harness.run import ARTIFACTS, REPOSITORY, RULES  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    args = parser.parse_args()
    sys.path.insert(0, str(args.repository / "packages/python/src"))
    import pandas as pd
    from open_building_analytics import run

    records = json.loads((ARTIFACTS / "results.json").read_text())["results"]
    actuals = json.loads((ARTIFACTS / "generated/actual.json").read_text())
    results = []
    for record, actual in zip(records, actuals, strict=True):
        folder = RULES[record["ruleId"]][0]
        path = args.repository / "rules" / folder / "vectors" / record["caseId"]
        case = json.loads((path / "case.json").read_text())
        with (path / "input.csv").open() as stream:
            reader = csv.DictReader(stream)
            rows = [
                {k: v if k == "timestamp_utc" else float(v) if v else None for k, v in row.items()}
                for row in reader
            ]
            frame = pd.DataFrame(
                {name: [row.get(name) for row in rows] for name in reader.fieldnames or []}
            )
        frame["timestamp_utc"] = pd.to_datetime(frame["timestamp_utc"], utc=True)
        expected = run(
            record["ruleId"], frame.set_index("timestamp_utc"), case.get("params", {})
        ).as_dict()
        fields = ["raw", "confirmed", "summary", "diagnostics", "timeline"]
        differences = [name for name in fields if actual[name] != expected[name]]
        results.append(
            {
                "ruleId": record["ruleId"],
                "caseId": record["caseId"],
                "pass": not differences,
                "differences": differences,
            }
        )
    (ARTIFACTS / "python-parity.json").write_text(json.dumps({"results": results}, indent=2) + "\n")
    print("Exact Python parity:", sum(r["pass"] for r in results), "/", len(results))
    if not results or any(not r["pass"] for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
