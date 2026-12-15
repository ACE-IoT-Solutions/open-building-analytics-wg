"""Serialize the two predeclared ordered-cohort hand controls; no evaluator."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)
EVIDENCE = ROOT.parent
witnesses = [
    json.loads(p.read_text())
    for p in (EVIDENCE / "aircx-extreme-scalar-overlay").glob("witness-*.json")
]
# These are previously frozen input-coordinate witnesses, not detector outputs.
inputs = {p["nominalWire"]: p["canonicalValue"] for p in witnesses}
zero = -17.77777777777778  # Frozen original °F:0 canonical coordinate.
PLAN = [
    (
        "target-order-lost-small-addend",
        ["a", "b", "c"],
        0,
        "0x0.0p+0",
        "Binding order a,b,c: (1e16+1) rounds to 1e16 at the binary64 tie, then -1e16 cancels to zero. Divide zero by3 ->0. All remaining target means are exact zero, so prior-day range0.",
    ),
    (
        "target-order-cancellation-first",
        ["a", "c", "b"],
        0.3333333333333333,
        "0x1.5555555555555p-2",
        "Binding order a,c,b: 1e16 plus -1e16 is exact zero; plus1 is exact1; divide3 once ->0x1.5555555555555p-2. All remaining target means are exact zero, so prior-day range is that same nearest-binary64 third. Sorting columns would silently change this metric.",
    ),
]
for identifier, order, result, bits, derivation in PLAN:
    source = ROOT / "cases/air-daily-supply-fault"
    case: dict[str, Any] = json.loads((source / "case.json").read_text())
    expected: dict[str, Any] = json.loads((source / "expected.json").read_text())
    case.update(id=identifier, kind="boundary", title=identifier)
    cohort = case["binding"]["optionalTargets"]["supplyTemperatureTarget"]
    template = deepcopy(cohort["members"][0])
    cohort["members"] = [
        dict(template, memberId="ordered." + name, column="target_" + name)
        for name in order
    ]
    cohort["scopeProvenance"] = (
        "Explicit fixed three-member ordered target cohort; order is commissioned metadata"
    )
    case["input"]["columns"].remove("target")
    case["input"]["columns"].extend(["target_a", "target_b", "target_c"])
    original = case["input"]["blocks"][0]
    first = deepcopy(original)
    first["repeat"] = 1
    later = deepcopy(original)
    later.update(startMicroseconds="300000000", repeat=288)
    for block in (first, later):
        del block["values"]["target"]
        block["values"].update(target_a=zero, target_b=zero, target_c=zero)
    first["values"].update(
        target_a=inputs[1e16], target_b=inputs[1], target_c=inputs[-1e16]
    )
    case["input"]["blocks"] = [first, later]
    case["basis"]["derivation"] = (
        derivation
        + " Both range values are <=2F, so the selected daily fault remains known. All parent evidence, count288, calendar and next-date pending state remain unchanged."
    )
    case["basis"]["canonicalWireWitnessIds"].extend(
        ["°F:0", "°F:1", "°F:10000000000000000", "°F:-10000000000000000"]
    )
    expected["envelope"]["completedRecords"][0]["metrics"]["targetRange"].update(
        value=result, wireHex=bits
    )
    out = ROOT / "cases" / identifier
    out.mkdir()
    for name, value in [("case.json", case), ("expected.json", expected)]:
        (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
