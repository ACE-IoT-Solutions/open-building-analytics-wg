"""Tests for VAV fault detection rules."""

import pandas as pd
import numpy as np


def test_stuck_damper():
    """Test VAV stuck damper detection rule."""
    from open_building_analytics.legacy.rules.vav import stuck_damper

    timestamps = pd.date_range(start="2024-01-01", periods=200, freq="5min")

    # Create varying damper commands but constant airflow (stuck damper)
    # Use larger amplitude to ensure std exceeds threshold
    damper_commands = [50.0 + 30.0 * np.sin(i / 5) for i in range(200)]

    data = pd.DataFrame(
        {
            "vav_damper_command": damper_commands,
            "vav_airflow": [500.0] * 200,  # Constant airflow (stuck)
            "vav_airflow_setpoint": [700.0] * 200,  # Error present
        },
        index=timestamps,
    )

    params = {
        "min_command_variation": 15.0,  # Lower threshold to catch variation
        "max_airflow_variation": 10.0,
        "airflow_error_threshold": 100.0,
        "min_duration_minutes": 30,
        "check_window_minutes": 60,
    }

    result = stuck_damper.run_analysis(data, params, "fault")

    assert "fault" in result.columns
    # Should detect fault in later periods once rolling window is populated
    assert result["fault"].sum() > 0


def test_leaking_reheat_valve():
    """Test VAV leaking reheat valve detection rule."""
    from open_building_analytics.legacy.rules.vav import leaking_reheat_valve

    timestamps = pd.date_range(start="2024-01-01", periods=100, freq="5min")
    data = pd.DataFrame(
        {
            "discharge_air_temp": [65.0] * 100,  # Higher than supply air
            "vav_airflow": [300.0] * 100,
            "reheat_command": [0.0] * 100,  # Commanded off
            "supply_air_temp": [55.0] * 100,  # From AHU
        },
        index=timestamps,
    )

    params = {
        "reheat_command_threshold": 5.0,
        "temp_rise_threshold": 3.0,
        "min_airflow": 50.0,
        "min_duration_minutes": 20,
    }

    result = leaking_reheat_valve.run_analysis(data, params, "fault")

    assert "fault" in result.columns
    assert result["fault"].sum() > 0


def test_zone_temp_sensor_bias():
    """Test VAV zone temperature sensor bias detection rule."""
    from open_building_analytics.legacy.rules.vav import zone_temp_sensor_bias

    timestamps = pd.date_range(start="2024-01-01", periods=100, freq="5min")
    data = pd.DataFrame(
        {
            "zone_temp": [72.0] * 100,  # Appears at setpoint
            "zone_temp_setpoint": [72.0] * 100,
            "vav_damper_command": [100.0] * 100,  # Extreme control (fully open)
            "vav_airflow": [600.0] * 100,
            "vav_airflow_setpoint": [300.0] * 100,  # Excessive airflow
        },
        index=timestamps,
    )

    params = {
        "temp_error_threshold": 1.0,
        "damper_extreme_threshold": 95.0,
        "airflow_extreme_ratio": 1.5,
        "min_duration_minutes": 60,
    }

    result = zone_temp_sensor_bias.run_analysis(data, params, "fault")

    assert "fault" in result.columns
    assert result["fault"].sum() > 0


def test_generate_sample_configs():
    """Test that all VAV rules generate valid sample configurations."""
    from open_building_analytics.legacy.rules.vav import (
        stuck_damper,
        leaking_reheat_valve,
        zone_temp_sensor_bias,
    )

    rules = [stuck_damper, leaking_reheat_valve, zone_temp_sensor_bias]

    for rule in rules:
        config = rule.generate_sample_config()
        assert "name" in config
        assert "description" in config
        assert "version" in config
        assert "params" in config
        assert "instances" in config
        assert len(config["instances"]) > 0
