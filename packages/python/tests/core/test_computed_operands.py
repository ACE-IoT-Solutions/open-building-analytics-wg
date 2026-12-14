"""Explicit current/processed evidence and row-local native diagnostic contracts."""

from dataclasses import replace

import pytest

from open_building_analytics.core.operands import KernelResult
from open_building_analytics.core.stages import StateGate, WindowSpec, evaluate_stages
from open_building_analytics.rules.g36.mzvav.fc06 import predicate
from test_independent_stages import simple_config


def test_current_and_processed_same_role_remain_distinct():
    config = replace(
        simple_config(),
        windows=(WindowSpec("temperature", 60, "mean"),),
        computed_diagnostics=("currentValue", "processedValue"),
    )

    def kernel(values):
        return KernelResult(
            values.current["temperature"] > values["temperature"],
            {
                "currentValue": values.current["temperature"],
                "processedValue": values.processed["temperature"],
            },
        )

    result = evaluate_stages(
        {"timestamps": [0, 60, 120], "columns": {"fan": [1, 1, 1], "temperature": [10, 30, 50]}},
        config,
        kernel,
    )
    assert result.raw == [None, True, True]
    assert result.diagnostics == {
        "mean": [None, 10, 30],
        "currentValue": [None, 30, 50],
        "processedValue": [None, 10, 30],
    }


def test_blocked_rows_do_not_reuse_prior_computed_evidence():
    config = replace(
        simple_config(), gate=StateGate("state", (1,)), computed_diagnostics=("value",)
    )
    result = evaluate_stages(
        {
            "timestamps": [0, 60, 120, 180, 240],
            "columns": {
                "fan": [1, 0, 1, 1, 1],
                "temperature": [10, 10, None, 10, 10],
                "state": [1, 1, 1, 1, 2],
            },
        },
        config,
        lambda _: KernelResult(True, {"value": 42}),
    )
    assert result.raw == [True, None, None, True, None]
    assert result.diagnostics["value"] == [42, None, None, 42, None]
    assert result.diagnostics["mean"] == [10, None, None, 10, 10]


@pytest.mark.parametrize("name", ["mean", "modeSuppressed", "testModeActive", ""])
def test_computed_names_cannot_shadow_declared_or_reserved_evidence(name):
    config = replace(simple_config(), computed_diagnostics=(name,))
    with pytest.raises(ValueError, match="diagnostic"):
        evaluate_stages({"timestamps": [], "columns": {}}, config, lambda _: True)


@pytest.mark.parametrize("output", [True, KernelResult(True, {}), KernelResult(True, {"other": 2})])
def test_computed_kernel_must_supply_exact_declared_fields(output):
    config = replace(simple_config(), computed_diagnostics=("value",))
    with pytest.raises(ValueError, match="KernelResult|diagnostic names"):
        evaluate_stages(
            {"timestamps": [0], "columns": {"fan": [1], "temperature": [10]}},
            config,
            lambda _: output,
        )


def test_known_eligibility_does_not_invent_a_representable_fraction():
    from open_building_analytics.core.operands import Operands

    current = {
        "mixed_air_temperature": 1e308,
        "return_air_temperature": 20.0,
        "outdoor_air_temperature_reference": 10.0,
        "active_minimum_outdoor_air_volume_flow_rate_setpoint": 0.2,
        "air_handling_unit_total_air_volume_flow_rate": 1.0,
    }
    result = predicate(
        Operands(current, current),
        {"minimumTemperatureSeparation": 6, "outdoorAirFractionError": 30},
    )
    assert result.raw is None
    assert result.diagnostics["inputEligibility"] == 1
    assert result.diagnostics["estimatedOutdoorAirFraction"] is None
