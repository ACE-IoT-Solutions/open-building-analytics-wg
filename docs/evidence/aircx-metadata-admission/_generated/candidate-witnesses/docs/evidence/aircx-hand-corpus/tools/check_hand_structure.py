"""Shape/static binding checks only; never computes an expected FDD value."""

import json
from pathlib import Path
import sys
from typing import Any, cast

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
PROPOSAL = ROOT.parent / "aircx-condition-proposal"
sys.path.insert(0, str(ROOT.parent / "aircx-condition-cases/tools"))
from aircx_static import inspect_request  # noqa: E402

schemas = PROPOSAL / "schemas"
registry = Registry()
# jsonschema exposes this concrete runtime class through protocol-only stubs.
validator_type = cast(Any, Draft202012Validator)
for path in schemas.glob("*.json"):
    registry = registry.with_resource(
        path.as_uri(), Resource.from_contents(json.loads(path.read_text()))
    )
count = 0
kinds = set()
for folder in sorted((ROOT / "cases").iterdir()):
    case = json.loads((folder / "case.json").read_text())
    expected = json.loads((folder / "expected.json").read_text())
    for value, name in [(case, "case"), (expected, "expected")]:
        path = schemas / f"{name}.schema.json"
        schema = json.loads(path.read_text())
        schema["$id"] = path.as_uri()
        errors = list(validator_type(schema, registry=registry).iter_errors(value))
        assert not errors, (folder.name, [e.message for e in errors])
    # Expand clocks and repeat literal values only. There is no comparison,
    # bank, eligibility, counter or expected-value evaluator in this checker.
    table = {"columns": case["input"]["columns"], "rows": []}
    for block in case["input"]["blocks"]:
        first = int(block["startMicroseconds"])
        step = int(block["stepMicroseconds"])
        for index in range(block["repeat"]):
            table["rows"].append(
                {
                    "epochMicroseconds": str(first + step * index),
                    "values": block["values"],
                }
            )
    inspect_request(case["conditionId"], case["binding"], table, case["parameters"])
    assert len(table["rows"]) == expected["envelope"]["inputCount"]
    assert sum(b["repeat"] for b in expected["observationBlocks"]) == len(table["rows"])
    assert expected["envelope"]["observationEligibility"] == []
    assert expected["envelope"]["conditionId"] == case["conditionId"]
    kinds.add(case["kind"])
    count += 1
assert kinds == {
    "fault",
    "healthy",
    "boundary",
    "missing",
    "gap",
    "irregular",
    "gate-off",
}
print(
    json.dumps(
        {"caseShapesPassed": count, "kinds": sorted(kinds), "fddEvaluation": False}
    )
)
