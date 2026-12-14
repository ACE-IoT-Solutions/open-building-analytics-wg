"""Root-authored pre-execution Boolean/finite-overflow supplement, byte-preserved."""

import json

import pytest

from open_building_analytics.apar import evaluate
from .helpers import ROOT, base, frame

CONTROLS = json.loads(
    (ROOT / "docs/evidence/apar-python-candidate/boolean-controls/controls.json").read_text()
)["controls"]


@pytest.mark.parametrize("case", CONTROLS, ids=lambda c: c["id"])
def test_root_hand_shortcircuit(case):
    number = int(case["ruleId"].split("r")[-1])
    card, binding, params = base(number)
    params.update(case["parameters"])
    params.update({"heatingTolerance": 0.02, "coolingTolerance": 0.02, "damperTolerance": 0.02})
    binding["tolerances"] = {"heating": 0.02, "cooling": 0.02, "mixing": 0.02}
    binding["mode"]["provenance"]["tolerances"] = dict(binding["tolerances"])
    row = case["input"]
    commands = (
        {"heating_valve_position_command": row["heatingCommandPercent"]}
        if number == 3
        else {"cooling_valve_position_command": row["coolingCommandPercent"]}
    )
    data = frame(
        row["timestamps"],
        row["occupied"],
        row["suppliedMode"],
        discharge_air_temperature=row["supplyAirTemperature"],
        discharge_air_temperature_setpoint=row["supplyAirTemperatureSetpoint"],
        **commands,
    )
    actual = evaluate(card, data, params, apar_binding=binding)
    for key in ("raw", "confirmed", "summary"):
        assert actual[key] == case["expected"][key]
    assert (
        actual["diagnostics"]["unrepresentableArithmetic"]
        == case["expected"]["unrepresentableArithmetic"]
    )
