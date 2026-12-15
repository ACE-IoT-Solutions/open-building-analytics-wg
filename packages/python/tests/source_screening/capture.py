"""Observed candidate outputs only; reads immutable goldens and never writes them."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--installed-target", type=Path)
    parser.add_argument(
        "--unregistered-candidate",
        action="store_true",
        help="Explicit private pre-promotion regression only",
    )
    args = parser.parse_args()
    if args.installed_target:
        sys.path.insert(0, str(args.installed_target.resolve()))
    import open_building_analytics.source_screening as candidate

    if args.installed_target:
        assert Path(candidate.__file__).resolve().is_relative_to(args.installed_target.resolve())
    helpers = runpy.run_path(str(Path(__file__).with_name("test_candidate.py")))
    cases = helpers["corpus"]()
    # Only immutable input records and declared controls are custody inputs here.
    root = helpers["ROOT"]
    input_roots = [
        root / "packages/python/tests/source_screening/fixtures",
        root / "docs/evidence/openfdd-ahu-screening-admission/parameter-admission-controls",
    ]
    output = args.output.resolve()
    assert not any(output.is_relative_to(folder.resolve()) for folder in input_roots)

    def custody():
        return {
            str(path): hashlib.sha256(path.read_bytes()).hexdigest()
            for folder in input_roots
            for path in sorted(folder.rglob("*"))
            if path.is_file()
        }

    evaluate = (
        candidate.evaluate_candidate if args.unregistered_candidate else candidate.evaluate_exact
    )

    before = custody()
    results = []
    successes = refusals = 0
    for path in cases:
        case, params, frame = helpers["load"](path)
        expected = json.loads((path / "expected.json").read_text())
        if "error" in expected:
            try:
                evaluate(case["ruleId"], frame, params, screening_binding=case["binding"])
            except candidate.ScreeningError as failure:
                assert failure.code == "source_execution_error" and failure.sqlstate == "22003"
                actual = {
                    "error": {
                        "code": failure.code,
                        "sqlstate": failure.sqlstate,
                        "path": failure.path,
                    }
                }
                refusals += 1
            else:
                raise AssertionError("Expected a typed batch arithmetic refusal")
        else:
            actual = evaluate(case["ruleId"], frame, params, screening_binding=case["binding"])
            helpers["compare"](actual, expected)
            successes += 1
        results.append(
            dict(ruleId=case["ruleId"], caseId=case["id"], origin=str(path), actual=actual)
        )
    assert len(results) == 183 and len({r["origin"] for r in results}) == 183
    assert custody() == before
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(row, allow_nan=False) + "\n" for row in results))
    print(
        json.dumps(
            dict(
                successes=successes,
                typedRefusals=refusals,
                total=len(results),
                module=candidate.__file__,
                custodyFiles=len(before),
                outputSha256=hashlib.sha256(args.output.read_bytes()).hexdigest(),
            )
        )
    )


if __name__ == "__main__":
    main()
