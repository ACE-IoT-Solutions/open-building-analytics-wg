"""Serialize predeclared two-regime mixing-sensor hand records; no evaluator."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)
plan = json.loads((ROOT / "sensor-atomic-hand-plan.json").read_text())
coordinates = {}
for path in [
    *ROOT.glob("scalar-temperature-*.json"),
    ROOT.parent / "aircx-additional-scalar-overlay/witnesses.json",
]:
    for witness in json.loads(path.read_text())["witnesses"]:
        coordinates[witness["nominalWire"]] = witness["canonicalValue"]
for control in plan["cases"]:
    source = (
        ROOT
        / "cases"
        / (
            "econ-sensor-mixing-fault"
            if control["status"] == "fault"
            else "econ-sensor-mixing-healthy"
        )
    )
    case: dict[str, Any] = json.loads((source / "case.json").read_text())
    expected: dict[str, Any] = json.loads((source / "expected.json").read_text())
    case.update(id=control["id"], kind="boundary", title=control["id"])
    original = case["input"]["blocks"][0]
    a = deepcopy(original)
    a["repeat"] = 10
    b = deepcopy(original)
    b.update(startMicroseconds="900000000", repeat=9)
    last = deepcopy(original)
    last.update(startMicroseconds="1800000000", repeat=1)
    for block, values in [(a, control["a"]), (b, control["b"]), (last, control["b"])]:
        block["values"].update(
            {
                key: coordinates[value]
                for key, value in zip(
                    ["outdoor", "return", "mixed"], values, strict=True
                )
            }
        )
    case["input"]["blocks"] = [a, b, last]
    case["basis"]["derivation"] = (
        plan["clock"]
        + " "
        + plan["handDerivation"]
        + " Attempted means and component states are literal entries in sensor-atomic-hand-plan.json. A matching pass qualifies the final current row; a matching fault latches the mixing problem. No detector generated either state."
    )
    case["basis"]["canonicalWireWitnessIds"] = [
        f"°F:{v}" for v in sorted(set(control["a"] + control["b"]))
    ]
    expected["envelope"]["inputCount"] = 20
    record = expected["envelope"]["completedRecords"][0]
    record["bounds"]["sampleCount"] = 20
    for key, value in zip(record["metrics"], control["attemptedMeans"], strict=True):
        record["metrics"][key] = (
            {
                "state": "not_evaluated",
                "reason": "short_circuit",
                "unit": "°F difference",
            }
            if value is None
            else {
                "state": "available",
                "value": value,
                "wireHex": float(value).hex(),
                "unit": "°F difference",
            }
        )
    for component, state in zip(
        record["components"], control["componentStates"], strict=True
    ):
        component.update(
            state=state, reason="short_circuit" if state == "not_evaluated" else None
        )
    expected["observationBlocks"][0]["repeat"] = 19
    out = ROOT / "cases" / control["id"]
    out.mkdir()
    for name, value in [("case.json", case), ("expected.json", expected)]:
        (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
