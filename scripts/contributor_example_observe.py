"""Actual CLI observation for the prepared one-rule tutorial; first mismatch stops."""

import hashlib
import json
from pathlib import Path
import pickle
import sys


def main() -> int:
    project, output = map(Path, sys.argv[1:])
    import open_building_analytics
    from open_building_analytics import conformance

    expected_source = project / "packages/python/src/open_building_analytics/__init__.py"
    if Path(open_building_analytics.__file__).resolve() != expected_source.resolve():
        raise RuntimeError("The tutorial imported a different checkout")
    manifest = json.loads((project / "prepared.json").read_text())
    before = {
        p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in manifest["dependencyFiles"]
    }
    if before != manifest["dependencyFiles"]:
        raise RuntimeError("Runtime dependency bytes differ before the first case")
    original = conformance.compare
    cases = manifest["expectedCaseIds"]
    observed = []

    def compare(actual, expected, tolerance, *, strict=False):
        case = cases[len(observed)]
        # Preserve actual before serialization, expected assertions or comparison.
        (output / (case + ".actual.pickle")).write_bytes(pickle.dumps(actual, protocol=5))
        (output / (case + ".actual.json")).write_text(
            json.dumps(actual, allow_nan=False, indent=2) + "\n"
        )
        literal = project / "rules/oba/ahu-pressure-above-limit/vectors" / case / "expected.json"
        if expected != json.loads(literal.read_text()):
            raise RuntimeError("CLI expectation is not the authored hand fixture")
        errors = original(actual, expected, tolerance, strict=strict)
        observed.append({"caseId": case, "errors": errors})
        (output / "observed.json").write_text(json.dumps(observed, indent=2) + "\n")
        if errors:
            raise RuntimeError("First tutorial mismatch: " + case)
        return errors

    conformance.compare = compare
    sys.argv = [
        "conformance",
        "--rules",
        "oba.ahu.pressure-above-limit",
        "--out",
        str(output / "report.json"),
    ]
    try:
        conformance.main()
    except SystemExit as error:
        if error.code != 0:
            raise
    else:
        raise RuntimeError("The conformance CLI returned without its exit status")
    if [row["caseId"] for row in observed] != cases or len(cases) != 8:
        raise RuntimeError("Tutorial CLI did not execute the complete eight-case hand corpus")
    forbidden = [name for name in sys.modules if name.startswith(("open_fdd", "openfdd"))]
    if forbidden:
        raise RuntimeError("Tutorial imported an upstream evaluator")
    (output / "scope.json").write_text(
        json.dumps(
            {
                "actualPackage": str(expected_source),
                "actualCases": len(observed),
                "originalCliCompareUsed": True,
                "rawBeforeComparison": True,
                "upstreamEvaluatorImports": forbidden,
                "registeredProductionRule": False,
            },
            indent=2,
        )
        + "\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
