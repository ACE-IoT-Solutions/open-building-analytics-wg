"""Control configuration and evidence preservation outside the rule adapter."""

from dataclasses import replace

import pytest

from open_building_analytics.core.stage_controls import ModeChange, Startup, TestMode as ControlTest
from open_building_analytics.core.stages import WindowSpec, evaluate_stages
from test_independent_stages import simple_config


@pytest.mark.parametrize("duration", [0, 7201, float("inf"), True])
def test_invalid_test_interval_rejected(duration):
    config = replace(simple_config(), test_mode=ControlTest(0, duration))
    with pytest.raises(ValueError, match="test mode"):
        evaluate_stages({"timestamps": [], "columns": {}}, config, lambda _: True)


def test_control_diagnostics_cannot_overwrite_measurement_diagnostics():
    config = replace(
        simple_config(),
        windows=(WindowSpec("temperature", 0, "testModeActive"),),
        test_mode=ControlTest(0, 60),
    )
    with pytest.raises(ValueError, match="collides"):
        evaluate_stages({"timestamps": [], "columns": {}}, config, lambda _: True)


def test_future_mode_is_not_rehabilitated_at_test_boundary():
    config = replace(
        simple_config(),
        startup=Startup(0),
        mode_change=ModeChange("changed", 0),
        test_mode=ControlTest(30, 60),
    )
    result = evaluate_stages(
        {
            "timestamps": [0, 120],
            "columns": {"fan": [1, 1], "temperature": [10, 10], "changed": [20, 20]},
        },
        config,
        lambda _: True,
    )
    assert result.timeline == {
        "timestamps": [0, 30, 90, 120],
        "raw": [None, None, None, True],
        "confirmed": [None, None, None, True],
    }
    assert result.raw == [None, True]
    assert result.summary["coveredSeconds"] == 0
