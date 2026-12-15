"""Read the literal preimplementation clock controls, never generate expected outcomes."""

import json
from pathlib import Path

from aircx_clock import (
    ContractError,
    calendar_context,
    load_zone,
    parse_clock,
    sequence,
)

ROOT = Path(__file__).resolve().parents[1]
CONTROLS = json.loads((ROOT / "controls/clock-hand.json").read_text())
TZIF = Path("/tmp/oba-aircx-calendar-source-20261214/compiled")
for case in CONTROLS["cases"]:
    expected = case["expected"]
    try:
        if case["operation"] == "parse":
            actual = {"tick": str(parse_clock(case["clock"]))}
        elif case["operation"] == "sequence":
            actual = {"ticks": [str(value) for value in sequence(case["clocks"])]}
        else:
            zone = load_zone(case["timezone"], pinned_directory=TZIF)
            actual = calendar_context(
                parse_clock(case["clock"]), zone, require_bounds=case["requireBounds"]
            )
    except ContractError as error:
        actual = {"error": error.code}
        if "row" in expected:
            actual["row"] = int(error.path.split("/")[3])
    assert actual == expected, (case["id"], actual, expected)
print(
    json.dumps(
        {
            "clockControlsPassed": len(CONTROLS["cases"]),
            "basis": "literal clock facts authored before parser/helper; pinned IANA2025b",
            "conditionKernels": 0,
            "conditionExpectedGeneration": False,
        }
    )
)
