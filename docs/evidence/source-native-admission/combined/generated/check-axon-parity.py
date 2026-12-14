"""Independent captured reference comparison only, never a runtime FDD implementation."""

import os
import sys
import json
from pathlib import Path

ROOT = Path("/tmp/oba-source-root-integration-20261214")
CATALOG = Path("/tmp/oba-source-root-integration-20261214")
REF = Path("/tmp/oba-source-root-integration-20261214/packages/python/src")
sys.path[:0] = [str(ROOT), str(REF)]
os.environ["OBA_REPOSITORY_ROOT"] = str(CATALOG)
import pandas as pd  # noqa: E402
from open_building_analytics import run  # noqa: E402
from open_building_analytics.openfdd_profile import evaluate_with_diagnostics  # noqa: E402
from packages.axon.harness.source_transport import csv_input  # noqa: E402
from packages.axon.harness.source_conformance import compare  # noqa: E402
from packages.axon.harness.run import RULES  # noqa: E402

PACKAGE = ROOT / "packages/axon"
BUILD = PACKAGE / "build"
source = [json.loads(s) for s in (BUILD / "generated/source-actual.jsonl").read_text().splitlines()]
assert len(source) == len({(r["ruleId"], r["caseId"]) for r in source}) == 413
expected_source = {}
for card_path in (CATALOG / "rules/openfdd").glob("*/card.yaml"):
    card = json.loads(card_path.read_text())
    for path in card_path.parent.glob("vectors/*/case.json"):
        case = json.loads(path.read_text())
        expected_source[(card["id"], case["id"])] = (card, path, case)
assert {(r["ruleId"], r["caseId"]) for r in source} == expected_source.keys()
for record in source:
    card, path, case = expected_source[(record["ruleId"], record["caseId"])]
    data = csv_input(path.parent / "input.csv")
    frame = pd.DataFrame(data["columns"], index=pd.Index(data["timestamps"]))
    params = dict(case["params"])
    if case["pollSeconds"] is not None:
        params["pollSeconds"] = case["pollSeconds"]
    reference = evaluate_with_diagnostics(card, frame, params)
    errors = compare(record["captured"], reference)
    assert not errors, (record["ruleId"], record["caseId"], errors)
    assert not compare(record["default"], {key: reference[key] for key in record["default"]})


def legacy_compare(a, b, path=""):
    if isinstance(b, dict):
        if not isinstance(a, dict) or a.keys() != b.keys():
            return [path + ":keys"]
        return [
            d for key, value in b.items() for d in legacy_compare(a[key], value, path + "/" + key)
        ]
    if isinstance(b, list):
        if not isinstance(a, list) or len(a) != len(b):
            return [path + ":length"]
        return [
            d for i, value in enumerate(b) for d in legacy_compare(a[i], value, path + "/" + str(i))
        ]
    if isinstance(b, bool):
        return [] if type(a) is bool and a is b else [path]
    return [] if a == b else [path]


zero_sign_differences = []
records = json.loads((BUILD / "results.json").read_text())["results"]
actual = json.loads((BUILD / "generated/actual.json").read_text())
assert (
    len(records) == len(actual) == 1005
    and len({(r["ruleId"], r["caseId"]) for r in records}) == 1005
)
for record, output in zip(records, actual, strict=True):
    path = CATALOG / "rules" / RULES[record["ruleId"]][0] / "vectors" / record["caseId"]
    case = json.loads((path / "case.json").read_text())
    frame = pd.read_csv(path / "input.csv", float_precision="round_trip")
    frame["timestamp_utc"] = pd.to_datetime(frame["timestamp_utc"], utc=True)
    reference = run(
        record["ruleId"], frame.set_index("timestamp_utc"), case.get("params", {})
    ).as_dict()
    fields = ["raw", "confirmed", "summary", "diagnostics", "timeline"]
    bit_errors = compare(
        {key: output[key] for key in fields}, {key: reference[key] for key in fields}
    )
    errors = legacy_compare(
        {key: output[key] for key in fields}, {key: reference[key] for key in fields}
    )
    if bit_errors and not errors:
        zero_sign_differences.append(
            {"ruleId": record["ruleId"], "caseId": record["caseId"], "paths": bit_errors}
        )
    assert not errors, (record["ruleId"], record["caseId"], errors)
receipt = {
    "sourceCasesFullFiveFieldsDiagnosticsTypedExecutionExact": 413,
    "canonicalCasesFullRawConfirmedSummaryDiagnosticsTimelineExact": 1005,
    "completeIdentitiesVerified": True,
    "sourceBooleanAndBinary64BitsStrict": True,
    "canonicalComparison": "Existing exact numerical/fullshape parity (legacy JSON normalizes signedzero)",
    "canonicalBitOnlyDifferences": zero_sign_differences,
    "tolerance": 0,
    "reference": "Combined public Python with preserved93e89native core",
    "fddMathInHarness": False,
}
(BUILD / "source-production-parity.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(receipt)
