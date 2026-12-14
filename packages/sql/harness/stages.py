"""Transport for independent SQL stage fixtures; no predicate/window/duration math in Python.

The three fixed synthetic SQL kernels are test adapters, not catalog rules. These stages have
no startup holdoff, mode suppression or commissioning configuration/integration. Existing rule
queries remain on their unchanged pipeline. Each invocation contains one equipment's history.
"""

import argparse
import csv
from datetime import datetime
import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.sql.harness.classifier_config import csv_number, finite  # noqa: E402
from packages.sql.harness.stage_transport import execute  # noqa: E402

SQL = ROOT / "packages/sql"
KERNELS = {
    "processed_temperature > 0": ("positive_temperature", {"temperature"}, set()),
    "processed_temperature > target": ("temperature_above_target", {"temperature"}, {"target"}),
    "processed_temperature_a > 0 AND processed_temperature_b > 0": (
        "positive_conjunction",
        {"temperature_a", "temperature_b"},
        set(),
    ),
}
DIAGNOSTICS = {
    "temperature": "averagedTemperature",
    "temperature_a": "averagedTemperatureA",
    "temperature_b": "averagedTemperatureB",
}


def numeric(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and finite(value) is not None
    )


def metadata(case):
    """Validate and bind fixture configuration, without evaluating observations."""
    if case.get("predicate") not in KERNELS:
        raise ValueError("unknown fixed SQL test kernel")
    kernel, measured_roles, current_roles = KERNELS[case["predicate"]]
    windows = case.get("smoothingWindows")
    if windows is None:
        windows = [{"role": case["smoothedRole"], "seconds": case["windowSeconds"]}]
    roles = [item["role"] for item in windows]
    if len(set(roles)) != len(roles) or set(roles) != measured_roles:
        raise ValueError("fixed kernel measurement roles must match unique windows")
    for item in windows:
        if not numeric(item["seconds"]) or item["seconds"] < 0:
            raise ValueError("invalid measurement window")
    proof = case["fanProof"]
    if (
        proof["source"] not in ("status", "command")
        or not isinstance(proof["column"], str)
        or not proof["column"]
    ):
        raise ValueError("invalid explicit fan proof binding")
    threshold = proof.get("threshold")
    if not numeric(threshold) or (proof["source"] == "command" and not 0 <= threshold <= 100):
        raise ValueError("invalid explicit fan proof threshold")
    allowed = case.get("allowedStates")
    if "allowedStates" in case and (
        not isinstance(allowed, list)
        or not allowed
        or len(set(allowed)) != len(allowed)
        or any(isinstance(state, bool) or state not in (1, 2, 3, 4, 5) for state in allowed)
    ):
        raise ValueError("invalid state allowlist")
    for name in ("maxGapSeconds", "confirmationSeconds", "coverageFloor"):
        value = case[name]
        if not numeric(value):
            raise ValueError(f"invalid stage parameter: {name}")
    if (
        case["maxGapSeconds"] <= 0
        or case["confirmationSeconds"] < 0
        or not 0 <= case["coverageFloor"] <= 1
    ):
        raise ValueError("stage parameter outside range")
    required = measured_roles | current_roles | set(case.get("currentRequiredRoles", []))
    columns = required | {proof["column"]}
    if allowed is not None:
        columns |= {"operating_state"}
    config = (
        proof["source"],
        proof["column"],
        threshold,
        "operating_state" if allowed is not None else None,
        allowed is not None,
        case["maxGapSeconds"],
        case["confirmationSeconds"],
        case["coverageFloor"],
    )
    return kernel, windows, required, columns, allowed, config


def evaluate_stage(case, timestamps, columns, engine="duckdb", dsn=None):
    """Run independent native stages on aligned normalized input, returning series/means/summary."""
    kernel, windows, required, bound, allowed, config = metadata(case)
    if not bound.issubset(columns):
        raise ValueError(f"missing required columns: {sorted(bound - columns.keys())}")
    if any(len(values) != len(timestamps) for values in columns.values()):
        raise ValueError("all input columns must align with timestamps")
    times = []
    for index, value in enumerate(timestamps):
        now = finite(value)
        if now is None or (times and now <= times[-1]):
            raise ValueError(f"invalid UTC timestamp at original row {index}")
        times.append(now)
    plan = {
        "config": config,
        "windows": windows,
        "required": required,
        "allowed": allowed,
        "kernel": SQL / "tests/kernels" / f"{kernel}.sql",
        "diagnostics": {item["role"]: DIAGNOSTICS[item["role"]] for item in windows},
    }
    result = execute(plan, times, columns, engine, dsn)
    # Preserve the standalone stage adapter's established output surface.
    return {name: result[name] for name in ("raw", "confirmed", "summary", "diagnostics")}


def evaluate_csv(case, path, engine="duckdb", dsn=None):
    """Read strict UTC CSV text and normalize nonnumeric/nonfinite measurements."""
    with Path(path).open() as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        roles = [name for name in reader.fieldnames or [] if name != "timestamp_utc"]
    timestamps = []
    for index, row in enumerate(rows):
        try:
            stamp = datetime.fromisoformat(row["timestamp_utc"].replace("Z", "+00:00"))
            offset = stamp.utcoffset()
            if offset is None or offset.total_seconds() != 0:
                raise ValueError("explicit UTC timestamp required")
            timestamps.append(stamp.timestamp())
        except (ValueError, TypeError, KeyError, OverflowError) as failure:
            raise ValueError(f"invalid UTC timestamp at original row {index}") from failure
    return evaluate_stage(
        case,
        timestamps,
        {role: [csv_number(row[role]) for row in rows] for role in roles},
        engine,
        dsn,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=["duckdb", "postgres"], default="duckdb")
    parser.add_argument("--dsn", default=os.environ.get("OBA_POSTGRES_DSN"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    results = []
    for path in sorted((ROOT / "classifiers/g36-mzvav/stages").glob("*/case.json")):
        case = json.loads(path.read_text())
        expected = json.loads((path.parent / "expected.json").read_text())
        actual = evaluate_csv(case, path.parent / "input.csv", args.engine, args.dsn)
        passed = all(actual[field] == value for field, value in expected.items())
        results.append({"caseId": case["id"], "pass": passed, "actual": actual})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"engine": args.engine, "results": results}, indent=2) + "\n")
    passed = sum(result["pass"] for result in results)
    print(f"SQL independent stages ({args.engine}): {passed}/{len(results)} passed")
    for result in results:
        if not result["pass"]:
            print(result["caseId"], result["actual"])
    return int(passed != len(results) or not results)


if __name__ == "__main__":
    sys.exit(main())
