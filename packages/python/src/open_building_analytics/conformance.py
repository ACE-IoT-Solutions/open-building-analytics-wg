"""Run shared golden vectors against the Python implementation."""

import argparse
import fnmatch
import json
import platform
import sys
from pathlib import Path

import pandas as pd

from . import __version__, run
from .cards import repository_root
from .core.timebase import utc_index


def compare(actual, expected, tolerance):
    errors = []
    for field in ("raw", "confirmed"):
        if actual[field] != expected[field]:
            errors.append(f"{field}: expected {expected[field]!r}, got {actual[field]!r}")
    for key, value in expected["summary"].items():
        observed = actual["summary"].get(key)
        equal = observed == value
        if key.endswith("Seconds") and isinstance(observed, (int, float)):
            equal = abs(observed - value) <= tolerance
        if not equal:
            errors.append(f"summary.{key}: expected {value!r}, got {observed!r}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", default="*")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--diagnostics-out", type=Path)
    args = parser.parse_args()
    root = repository_root()
    sys.path.insert(0, str(root))
    from conformance.provenance import corpus_digest

    results = []
    diagnostics = []
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        if not fnmatch.fnmatchcase(card["id"], args.rules):
            continue
        if card["implementations"]["python"]["status"] == "not_implemented":
            continue
        for case_path in sorted(path.parent.glob("vectors/*/case.json")):
            case = json.loads(case_path.read_text())
            expected = json.loads((case_path.parent / "expected.json").read_text())
            errors = []
            try:
                # Preserve authored decimal-to-f64 inputs across pandas/platform parsers.
                # pandas supports round_trip; bundled parser stubs omit that valid option.
                # pyrefly: ignore [no-matching-overload]
                frame = pd.read_csv(case_path.parent / "input.csv", float_precision="round_trip")
                frame.index = utc_index(frame.pop("timestamp_utc"))
                actual = run(card["id"], frame, case.get("params")).as_dict()
                diagnostics.append(
                    {
                        "ruleId": card["id"],
                        "caseId": case["id"],
                        "diagnostics": actual["diagnostics"],
                    }
                )
                tolerance = case.get("tolerance", 0)
                if isinstance(tolerance, dict):
                    tolerance = tolerance.get("absoluteSeconds", 0)
                errors = compare(actual, expected, tolerance)
            except (ValueError, KeyError, NotImplementedError) as error:
                errors = [str(error)]
            results.append(
                {
                    "ruleId": card["id"],
                    "caseId": case["id"],
                    "level": 2,
                    "pass": not errors,
                    "differences": errors,
                    "implementationVersion": __version__,
                    "runtimeVersion": platform.python_version(),
                }
            )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(
            {
                "language": "python",
                "corpusDigest": corpus_digest(root, "python"),
                "results": results,
            },
            indent=2,
        )
        + "\n"
    )
    failed = [result for result in results if not result["pass"]]
    if args.diagnostics_out:
        args.diagnostics_out.parent.mkdir(parents=True, exist_ok=True)
        args.diagnostics_out.write_text(
            "[\n" + ",\n".join(json.dumps(item) for item in diagnostics) + "\n]\n"
        )
    for result in failed:
        print(f"{result['ruleId']} / {result['caseId']}: {result['differences']}")
    print(f"Python conformance: {len(results) - len(failed)}/{len(results)} passed")
    raise SystemExit(1 if failed or not results else 0)


if __name__ == "__main__":
    main()
