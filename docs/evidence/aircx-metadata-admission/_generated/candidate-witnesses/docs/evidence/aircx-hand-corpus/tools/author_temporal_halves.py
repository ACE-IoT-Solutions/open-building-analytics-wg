"""Literal bank snapshots from the independent hand plan, not a detector."""

from copy import deepcopy
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)
sys.path.insert(0, str(ROOT.parent / "aircx-condition-cases/tools"))
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402

plan = json.loads((ROOT / "temporal-halves-hand-plan.json").read_text())
for hand in plan["cases"]:
    source = ROOT / "cases/air-low-pressure-fault"
    case: dict[str, Any] = json.loads((source / "case.json").read_text())
    expected: dict[str, Any] = json.loads((source / "expected.json").read_text())
    case.update(id=hand["id"], kind="boundary", title=hand["id"])
    original = case["input"]["blocks"][0]
    blocks = []
    if hand["id"] == "air-temporal-even-halves":
        warm = deepcopy(original)
        warm["repeat"] = 15
        blocks.append(warm)
        # Literal chronology only; values are predeclared, not calculated outcomes.
        times = [
            "900000000",
            "960000000",
            "1020000000",
            "1080000000",
            "1140000000",
            "1200000000",
            "1260000000",
            "1320000000",
            "1380000000",
            "1440000000",
            "1500000000",
            "1560000000",
            "1620000000",
            "1680000000",
            "1740000000",
            "1800000000",
        ]
        for t, v in zip(times, [100, 90, 30, 20] * 4, strict=True):
            b = deepcopy(original)
            b.update(startMicroseconds=t, repeat=1)
            b["values"]["dampers"] = v
            blocks.append(b)
        trigger = deepcopy(original)
        trigger.update(startMicroseconds="1860000000", repeat=1)
        blocks.append(trigger)
        upper = 95
        lower = {
            "state": "available",
            "value": 25,
            "wireHex": "0x1.9000000000000p+4",
            "unit": "%",
        }
        states = ["known_true", "known_false"]
    else:
        case["parameters"] = {"analysisWindowSeconds": 600, "minimumSamples": 3}
        warm = deepcopy(original)
        warm.update(stepMicroseconds="300000000", repeat=3)
        blocks.append(warm)
        for t, v in [
            ("900000000", 100),
            ("1200000000", 80),
            ("1500000000", 20),
            ("1800000000", 100),
        ]:
            b = deepcopy(original)
            b.update(startMicroseconds=t, stepMicroseconds="300000000", repeat=1)
            b["values"]["dampers"] = v
            blocks.append(b)
        env = expected["envelope"]
        env["inputCount"] = 7
        env["completedRecords"][0]["bounds"].update(
            firstSampleMicros="900000000",
            lastSampleMicros="1500000000",
            sampleCount=3,
            spanMicroseconds="600000000",
        )
        env["completedRecords"][0]["emittedAtMicros"] = "1800000000"
        env["pendingState"][0]["bounds"].update(
            firstSampleMicros="1800000000", lastSampleMicros="1800000000"
        )
        expected["observationBlocks"][0]["repeat"] = 3
        expected["observationBlocks"][1]["repeat"] = 4
        upper = 90
        lower = {"state": "not_evaluated", "reason": "short_circuit", "unit": "%"}
        states = ["known_false", "not_evaluated"]
    case["input"]["blocks"] = blocks
    case["basis"]["derivation"] = hand["input"] + ". " + hand["condition"]
    record = expected["envelope"]["completedRecords"][0]
    record["status"] = "pass"
    record["metrics"] = {
        "upperHalfMeanDamper": {
            "state": "available",
            "value": upper,
            "wireHex": float(upper).hex(),
            "unit": "%",
        },
        "lowerHalfMeanDamper": lower,
    }
    for component, state in zip(record["components"], states, strict=True):
        component.update(
            state=state, reason="short_circuit" if state == "not_evaluated" else None
        )
    expected["envelope"]["parameterEvidence"] = resolve_parameters(
        CONDITIONS[case["conditionId"]], case["binding"], case["parameters"]
    )["evidence"]
    out = ROOT / "cases" / hand["id"]
    out.mkdir()
    for name, value in [("case.json", case), ("expected.json", expected)]:
        (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
