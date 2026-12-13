"""Tests for AHU fault detection rules."""

import pandas as pd


def test_fan_belt_slippage():
    """Test AHU fan belt slippage detection rule."""
    from open_building_analytics.legacy.rules.ahu import fan_belt_slippage

    # Create sample data with fan belt slippage condition
    timestamps = pd.date_range(start="2024-01-01", periods=100, freq="5min")
    data = pd.DataFrame(
        {
            "fan_speed_command": [80.0] * 100,
            "supply_airflow": [6000.0] * 100,  # Low airflow for high speed
            "static_pressure": [1.2] * 100,  # Low pressure for high speed
        },
        index=timestamps,
    )

    params = {
        "design_airflow": 10000.0,
        "design_pressure": 2.5,
        "speed_threshold": 50.0,
        "airflow_ratio_threshold": 0.75,
        "pressure_ratio_threshold": 0.75,
        "min_duration_minutes": 15,
    }

    result = fan_belt_slippage.run_analysis(data, params, "fault")

    # Should detect fault
    assert "fault" in result.columns
    assert result["fault"].sum() > 0


def test_oa_damper_stuck_closed():
    """Test OA damper stuck closed detection rule."""
    from open_building_analytics.legacy.rules.ahu import oa_damper_stuck_closed

    timestamps = pd.date_range(start="2024-01-01", periods=100, freq="5min")
    data = pd.DataFrame(
        {
            "oa_damper_command": [80.0] * 100,  # Commanded open
            "mixed_air_temp": [72.0] * 100,  # Close to RAT
            "return_air_temp": [72.0] * 100,
            "outdoor_air_temp": [55.0] * 100,  # Favorable for economizing
        },
        index=timestamps,
    )

    params = {
        "damper_command_threshold": 50.0,
        "temp_diff_threshold": 2.0,
        "economizer_high_limit": 65.0,
        "min_oat_rat_diff": 5.0,
        "min_duration_minutes": 30,
    }

    result = oa_damper_stuck_closed.run_analysis(data, params, "fault")

    assert "fault" in result.columns
    assert result["fault"].sum() > 0


def test_leaking_cooling_valve():
    """Test leaking cooling coil valve detection rule."""
    from open_building_analytics.legacy.rules.ahu import leaking_cooling_valve

    timestamps = pd.date_range(start="2024-01-01", periods=100, freq="5min")
    data = pd.DataFrame(
        {
            "cooling_valve_command": [0.0] * 100,  # Commanded closed
            "supply_air_temp": [52.0] * 100,  # Cooler than MAT
            "mixed_air_temp": [68.0] * 100,
            "supply_fan_status": [1] * 100,  # Fan on
        },
        index=timestamps,
    )

    params = {
        "valve_command_threshold": 5.0,
        "temp_diff_threshold": 2.0,
        "min_duration_minutes": 20,
        "require_fan_on": True,
    }

    result = leaking_cooling_valve.run_analysis(data, params, "fault")

    assert "fault" in result.columns
    assert result["fault"].sum() > 0


def test_generate_sample_configs():
    """Test that all AHU rules generate valid sample configurations."""
    from open_building_analytics.legacy.rules.ahu import (
        fan_belt_slippage,
        oa_damper_stuck_closed,
        leaking_cooling_valve,
        leaking_heating_valve,
        mat_sensor_bias,
    )

    rules = [
        fan_belt_slippage,
        oa_damper_stuck_closed,
        leaking_cooling_valve,
        leaking_heating_valve,
        mat_sensor_bias,
    ]

    for rule in rules:
        config = rule.generate_sample_config()
        assert "name" in config
        assert "description" in config
        assert "version" in config
        assert "params" in config
        assert "instances" in config
        assert len(config["instances"]) > 0
