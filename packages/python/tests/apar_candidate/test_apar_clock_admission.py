"""Independent Root pre-evaluation clock controls; no changed numerical oracles."""

import json
from pathlib import Path

import pandas as pd
import pytest

from open_building_analytics.apar import APARError, evaluate
from .helpers import base, frame

ROOT = Path(__file__).resolve().parents[4]
CONTROLS = json.loads(
    (ROOT / "docs/evidence/apar-python-clock-overlay/hand-controls/controls.json").read_text()
)["controls"]


@pytest.mark.parametrize("case", CONTROLS, ids=lambda case: case["id"])
def test_independent_datetime_admission(case):
    card, binding, params = base(4)
    times = pd.to_datetime(
        [int(value) if value is not None else None for value in case["utcNanoseconds"]],
        unit="ns",
        utc=True,
    )
    data = frame(times, [1, 1], [1, 1], heating_valve_position_command=[100, 100])
    expected = case["expected"]
    if not expected["accepted"]:
        with pytest.raises(APARError) as caught:
            evaluate(card, data, params, apar_binding=binding)
        assert (caught.value.code, caught.value.path) == (expected["code"], expected["path"])
    else:
        actual = evaluate(card, data, params, apar_binding=binding)
        projected = actual["timeline"]["timestamps"]
        assert (projected[1] - projected[0] == 60.0) is expected["admitted60SecondLink"]
        if "projectedSeconds" in expected:
            assert projected == expected["projectedSeconds"]


def test_uniform_wrong_hardware_label_refuses_exact_identity():
    card, binding, params = base(4)
    binding["equipmentId"] = "AHU-A"
    data = frame(
        [0, 60],
        [1, 1],
        [1, 1],
        heating_valve_position_command=[100, 100],
        equipment_id=["AHU-B", "AHU-B"],
    )
    with pytest.raises(APARError) as caught:
        evaluate(card, data, params, apar_binding=binding)
    assert caught.value.code == "equipment_identity_mismatch"
    assert caught.value.path == "/columns/equipment_id"
