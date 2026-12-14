"""Transport and literal comparison for native compiled classifier/stage utilities."""

import argparse
import csv
from datetime import datetime
import json
import math
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.run import (  # noqa: E402
    ARTIFACTS,
    canonical,
    REPOSITORY,
    execute_script,
    literal,
    parse_output,
)


def json_literal(value):
    """NA preserves explicit null object members, unlike Haystack's absent null tags."""
    if value is None:
        return "na()"
    if isinstance(value, dict):
        return "{" + ", ".join(literal(k) + ": " + json_literal(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(json_literal(v) for v in value) + "]"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        try:
            if not math.isfinite(value):
                return "na()"
        except OverflowError:
            return "na()"
    return literal(value)


def scalar(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError, OverflowError):
        return None


def csv_inputs(path):
    with path.open() as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        names = [name for name in reader.fieldnames or [] if name != "timestamp_utc"]
    times = []
    for row in rows:
        try:
            match = re.fullmatch(
                r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:[.,](\d{1,9}))?(Z|\+00:00)",
                row["timestamp_utc"],
            )
            if match is None:
                raise ValueError("explicit UTC timestamp required")
            seconds = datetime.fromisoformat(match[1] + "+00:00").timestamp()
            if match[2]:
                seconds += int(match[2]) / 10 ** len(match[2])
            times.append(seconds)
        except (ValueError, TypeError, OverflowError):
            times.append(None)
    return {
        "timestamps": times,
        "columns": {name: [scalar(row.get(name)) for row in rows] for name in names},
    }


def classifier(repository, isolated_inputs=False):
    script = "results: []\n"
    cases = []
    for path in sorted((repository / "classifiers/g36-mzvav/vectors").glob("*/case.json")):
        case = json.loads(path.read_text())
        cases.append((case["id"], json.loads((path.parent / "expected.json").read_text())))
        script += "results = results.add(obaClassifyOperatingState("
        script += json_literal(case["binding"]) + ", "
        script += json_literal(csv_inputs(path.parent / "input.csv")) + "))\n"
    script += 'echo("OBA_BEGIN"); print(results, {json}); echo("OBA_END")\n'
    actuals = parse_output(
        execute_script(
            script,
            "classifier",
            library=True,
            repository=repository,
            isolated_inputs=isolated_inputs,
        )
    )
    results = []
    for (name, expected), actual in zip(cases, actuals, strict=True):
        if "rows" in actual:
            actual = {
                "rows": [
                    {
                        "state": int(float(row["state"])) if row.get("state") is not None else None,
                        "assessment": row["assessment"],
                        "reason": row.get("reason"),
                        "input": row.get("input"),
                    }
                    for row in actual["rows"]
                ]
            }
        results.append({"caseId": name, "pass": actual == expected, "actual": actual})
    return results


def stages(repository, isolated_inputs=False):
    script = "results: []\ngrid: null\n"
    cases = []
    for path in sorted((repository / "classifiers/g36-mzvav/stages").glob("*/case.json")):
        case = json.loads(path.read_text())
        expected = json.loads((path.parent / "expected.json").read_text())
        cases.append((case["id"], expected))
        script += "grid = obaEvaluateStageFixture(" + json_literal(case) + ", "
        script += json_literal(csv_inputs(path.parent / "input.csv")) + ")\n"
        script += 'results = results.add({rows: grid.toRecList, summary: grid.meta["summary"], timeline: grid.meta["timeline"], diagnosticNames: '
        script += literal(list(expected.get("diagnostics", {}))) + "})\n"
    script += 'echo("OBA_BEGIN"); print(results, {json}); echo("OBA_END")\n'
    actuals = parse_output(
        execute_script(
            script, "stages", library=True, repository=repository, isolated_inputs=isolated_inputs
        )
    )
    results = []
    for (name, expected), record in zip(cases, actuals, strict=True):
        actual = canonical(record)
        differences = [field for field, value in expected.items() if actual[field] != value]
        results.append(
            {"caseId": name, "pass": not differences, "differences": differences, "actual": actual}
        )
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--isolated-inputs", action="store_true")
    args = parser.parse_args()
    for name in ("classifier-results.json", "stage-results.json"):
        (ARTIFACTS / name).unlink(missing_ok=True)
    results = classifier(args.repository, args.isolated_inputs)
    stage_results = stages(args.repository, args.isolated_inputs)
    (ARTIFACTS / "stage-results.json").write_text(
        json.dumps({"results": stage_results}, indent=2) + "\n"
    )
    print("Compiled stages:", sum(row["pass"] for row in stage_results), "/", len(stage_results))
    output = ARTIFACTS / "classifier-results.json"
    output.write_text(json.dumps({"results": results}, indent=2) + "\n")
    for row in results:
        if not row["pass"]:
            print(row)
    print("Compiled classifier:", sum(row["pass"] for row in results), "/", len(results))
    return int(not results or any(not row["pass"] for row in results + stage_results))


if __name__ == "__main__":
    raise SystemExit(main())
