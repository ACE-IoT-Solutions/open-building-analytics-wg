"""Pytest configuration and fixtures for testing."""

import pandas as pd
import pytest
from datetime import datetime


@pytest.fixture
def sample_timestamps():
    """Generate sample timestamps for 24 hours at 5-minute intervals."""
    start = datetime(2024, 1, 1, 0, 0, 0)
    return pd.date_range(start=start, periods=288, freq="5min")


@pytest.fixture
def healthy_ahu_data(sample_timestamps):
    """Generate healthy AHU data with no faults."""
    data = {
        "timestamp": sample_timestamps,
        "outdoor_air_temp": [20.0 + 5 * i / 288 for i in range(288)],
        "return_air_temp": [22.0] * 288,
        "mixed_air_temp": [21.0] * 288,
        "supply_air_temp": [21.0] * 288,  # Same as mixed air (no cooling)
        "supply_air_temp_setpoint": [21.0] * 288,
        "outdoor_air_damper_cmd": [30.0] * 288,  # percent open
        "return_air_damper_cmd": [70.0] * 288,
        "cooling_valve_cmd": [0.0] * 288,
        "heating_valve_cmd": [0.0] * 288,
        "supply_fan_status": [1] * 288,
        "supply_fan_speed": [60.0] * 288,
        "duct_static_pressure": [2.5] * 288,
        "duct_static_pressure_sp": [2.5] * 288,
        "supply_airflow": [10000.0] * 288,
        "filter_diff_pressure": [0.5] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def ahu_data_leaking_cooling_valve(sample_timestamps):
    """Generate AHU data with a leaking cooling valve fault."""
    data = {
        "timestamp": sample_timestamps,
        "outdoor_air_temp": [20.0] * 288,
        "return_air_temp": [22.0] * 288,
        "mixed_air_temp": [21.0] * 288,
        "supply_air_temp": [18.0] * 288,  # Lower than mixed air temp!
        "supply_air_temp_setpoint": [21.0] * 288,
        "outdoor_air_damper_cmd": [30.0] * 288,
        "return_air_damper_cmd": [70.0] * 288,
        "cooling_valve_cmd": [0.0] * 288,  # Valve commanded closed
        "heating_valve_cmd": [0.0] * 288,
        "supply_fan_status": [1] * 288,
        "supply_fan_speed": [60.0] * 288,
        "duct_static_pressure": [2.5] * 288,
        "duct_static_pressure_sp": [2.5] * 288,
        "supply_airflow": [10000.0] * 288,
        "filter_diff_pressure": [0.5] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def ahu_data_stuck_oa_damper_closed(sample_timestamps):
    """Generate AHU data with outdoor air damper stuck closed."""
    # Create varying damper commands with large swings to show system is trying to modulate
    # Vary between 20% and 80% to create significant standard deviation
    oa_damper_cmds = [20.0 + 60.0 * (i % 2) for i in range(288)]
    ra_damper_cmds = [80.0 - 60.0 * (i % 2) for i in range(288)]

    data = {
        "timestamp": sample_timestamps,
        "outdoor_air_temp": [15.0] * 288,  # Cool outdoor conditions
        "return_air_temp": [22.0] * 288,
        "mixed_air_temp": [22.0] * 288,  # Mixed air = return air (no OA, damper stuck!)
        "supply_air_temp": [13.0] * 288,
        "supply_air_temp_setpoint": [13.0] * 288,
        "outdoor_air_damper_cmd": oa_damper_cmds,  # Commanded to vary significantly
        "return_air_damper_cmd": ra_damper_cmds,  # Commanded to vary significantly
        "cooling_valve_cmd": [50.0] * 288,  # Heavy cooling needed
        "heating_valve_cmd": [0.0] * 288,
        "supply_fan_status": [1] * 288,
        "supply_fan_speed": [60.0] * 288,
        "duct_static_pressure": [2.5] * 288,
        "duct_static_pressure_sp": [2.5] * 288,
        "supply_airflow": [10000.0] * 288,
        "filter_diff_pressure": [0.5] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def ahu_data_sensor_bias(sample_timestamps):
    """Generate AHU data with mixed air temperature sensor bias."""
    data = {
        "timestamp": sample_timestamps,
        "outdoor_air_temp": [15.0] * 288,
        "return_air_temp": [22.0] * 288,
        "mixed_air_temp": [25.0] * 288,  # Physically impossible (> both OA and RA)
        "supply_air_temp": [13.0] * 288,
        "supply_air_temp_setpoint": [13.0] * 288,
        "outdoor_air_damper_cmd": [30.0] * 288,
        "return_air_damper_cmd": [70.0] * 288,
        "cooling_valve_cmd": [0.0] * 288,
        "heating_valve_cmd": [0.0] * 288,
        "supply_fan_status": [1] * 288,
        "supply_fan_speed": [60.0] * 288,
        "duct_static_pressure": [2.5] * 288,
        "duct_static_pressure_sp": [2.5] * 288,
        "supply_airflow": [10000.0] * 288,
        "filter_diff_pressure": [0.5] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def healthy_vav_data(sample_timestamps):
    """Generate healthy VAV box data."""
    data = {
        "timestamp": sample_timestamps,
        "zone_temp": [22.0] * 288,
        "zone_temp_setpoint": [22.0] * 288,
        "vav_airflow": [500.0] * 288,
        "vav_airflow_setpoint": [500.0] * 288,
        "vav_damper_position": [60.0] * 288,
        "discharge_air_temp": [13.0] * 288,
        "supply_air_temp": [13.0] * 288,  # From AHU
        "reheat_valve_cmd": [0.0] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def vav_data_leaking_reheat_valve(sample_timestamps):
    """Generate VAV data with leaking reheat valve."""
    data = {
        "timestamp": sample_timestamps,
        "zone_temp": [22.0] * 288,
        "zone_temp_setpoint": [22.0] * 288,
        "vav_airflow": [500.0] * 288,
        "vav_airflow_setpoint": [500.0] * 288,
        "vav_damper_position": [60.0] * 288,
        "discharge_air_temp": [18.0] * 288,  # Higher than supply air!
        "supply_air_temp": [13.0] * 288,
        "reheat_valve_cmd": [0.0] * 288,  # Valve commanded closed
    }
    return pd.DataFrame(data)


@pytest.fixture
def vav_data_stuck_damper(sample_timestamps):
    """Generate VAV data with stuck damper."""
    data = {
        "timestamp": sample_timestamps,
        "zone_temp": [25.0] * 288,  # Too hot
        "zone_temp_setpoint": [22.0] * 288,
        "vav_airflow": [200.0] * 288,  # Low airflow
        "vav_airflow_setpoint": [500.0] * 288,  # Requesting more
        "vav_damper_position": [100.0] * 288,  # Fully open but not meeting setpoint
        "discharge_air_temp": [13.0] * 288,
        "supply_air_temp": [13.0] * 288,
        "reheat_valve_cmd": [0.0] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def vav_data_with_missing_values(sample_timestamps):
    """Generate VAV data with missing/NaN values."""
    data = {
        "timestamp": sample_timestamps,
        "zone_temp": [22.0] * 288,
        "zone_temp_setpoint": [22.0] * 288,
        "vav_airflow": [float("nan")] * 100
        + [500.0] * 188,  # Missing first 100 readings
        "vav_airflow_setpoint": [500.0] * 288,
        "vav_damper_position": [60.0] * 288,
        "discharge_air_temp": [13.0] * 288,
        "supply_air_temp": [13.0] * 288,
        "reheat_valve_cmd": [0.0] * 288,
    }
    return pd.DataFrame(data)
