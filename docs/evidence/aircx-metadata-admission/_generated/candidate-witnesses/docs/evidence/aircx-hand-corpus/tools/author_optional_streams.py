"""Serialize literal optional-stream controls; no detector or arithmetic evaluation."""

import json
from pathlib import Path
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)
PLAN = [
    (
        "air-daily-supply-fault",
        "air-selected-sat-ignores-missing-pressure-target",
        "ductPressureTarget",
        "Pa",
        None,
        "The selected SAT-reset stream retains all 288 complete target observations and zero target range. A separately bound pressure target is missing in every row. That unrelated optional stream is not selected, so its values are not collected and do not add missing-evidence flags or outputs.",
    ),
    (
        "hw-daily-supply-fault",
        "hw-selected-supply-ignores-missing-pressure-target",
        "loopPressureTarget",
        "Pa",
        None,
        "The selected supply-water target reset retains 288 complete eligible targets and zero range. A separately commissioned differential-pressure target is missing throughout. Full HW parent evidence remains complete; this unselected optional target neither gates the parent nor creates an output.",
    ),
    (
        "air-daily-pressure-fault",
        "air-selected-pressure-skips-unrelated-target-overflow",
        "supplyTemperatureTarget",
        "°C",
        1.7976931348623157e308,
        "The selected pressure-reset stream retains 288 complete zero-pressure targets, hence target range zero. The unrelated SAT target is a finite canonical Celsius value MAX on every row. Its Fahrenheit conversion would overflow if attempted, but this entrypoint does not select or evaluate it. No arithmetic-unavailable reason or unrelated target output is invented.",
    ),
]
for source, identifier, target, unit, value, derivation in PLAN:
    folder = ROOT / "cases" / source
    case: dict[str, Any] = json.loads((folder / "case.json").read_text())
    expected = json.loads((folder / "expected.json").read_text())
    case.update(
        id=identifier, kind="missing" if value is None else "boundary", title=identifier
    )
    case["binding"]["optionalTargets"][target] = {
        "cohortId": "unselected-target",
        "unit": unit,
        "members": [
            {
                "memberId": "unselected.1",
                "equipmentId": case["binding"]["equipmentId"],
                "column": "unselected",
                "provenance": "Explicit synthetic unrelated controller target",
            }
        ],
        "scopeProvenance": "Fixed unselected optional stream; no installation claim",
    }
    case["input"]["columns"].append("unselected")
    for block in case["input"]["blocks"]:
        block["values"]["unselected"] = value
    case["basis"]["derivation"] = derivation
    out = ROOT / "cases" / identifier
    out.mkdir()
    (out / "case.json").write_text(
        json.dumps(case, indent=2, ensure_ascii=False) + "\n"
    )
    (out / "expected.json").write_bytes((folder / "expected.json").read_bytes())
