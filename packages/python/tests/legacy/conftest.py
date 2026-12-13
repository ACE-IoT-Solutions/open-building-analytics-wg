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
        "vav_airflow": [float("nan")] * 100 + [500.0] * 188,  # Missing first 100 readings
        "vav_airflow_setpoint": [500.0] * 288,
        "vav_damper_position": [60.0] * 288,
        "discharge_air_temp": [13.0] * 288,
        "supply_air_temp": [13.0] * 288,
        "reheat_valve_cmd": [0.0] * 288,
    }
    return pd.DataFrame(data)


# ========== Water-Side Equipment Fixtures ==========


@pytest.fixture
def healthy_cooling_tower_data(sample_timestamps):
    """Generate healthy cooling tower data."""
    data = {
        "timestamp": sample_timestamps,
        "fan_power_or_current": [18.0] * 288,  # Expected full-load current
        "leaving_water_temp": [85.0] * 288,
        "wet_bulb_temp": [75.0] * 288,  # Design approach = 10°F
        "fan_speed": [1750.0] * 288,  # RPM
        "fan_speed_cmd": [1750.0] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def cooling_tower_data_fan_failure(sample_timestamps):
    """Generate cooling tower data with fan motor failure."""
    data = {
        "timestamp": sample_timestamps,
        "fan_power_or_current": [5.0] * 288,  # Low current (72% below expected 18A)
        "leaving_water_temp": [92.0] * 288,  # High LWT
        "wet_bulb_temp": [75.0] * 288,  # Approach = 17°F (excessive)
        "fan_speed": [500.0] * 288,  # Low RPM
        "fan_speed_cmd": [1750.0] * 288,  # Commanded full speed
    }
    return pd.DataFrame(data)


@pytest.fixture
def healthy_chiller_data(sample_timestamps):
    """Generate healthy chiller data."""
    data = {
        "timestamp": sample_timestamps,
        "condenser_entering_water_temp": [85.0] * 288,
        "condenser_leaving_water_temp": [90.0] * 288,
        "condenser_refrigerant_pressure": [810.0] * 288,  # Results in ~92°F sat (2°F approach)
        "evaporator_refrigerant_pressure": [40.0] * 288,
        "chiller_power": [325.0] * 288,  # kW
        "cooling_load": [500.0] * 288,  # tons (0.65 kW/ton - efficient)
    }
    return pd.DataFrame(data)


@pytest.fixture
def chiller_data_condenser_fouling(sample_timestamps):
    """Generate chiller data with condenser fouling."""
    data = {
        "timestamp": sample_timestamps,
        "condenser_entering_water_temp": [85.0] * 288,
        "condenser_leaving_water_temp": [85.0] * 288,  # Low delta T (poor heat transfer)
        "condenser_refrigerant_pressure": [900.0]
        * 288,  # High pressure (~100°F sat, 15°F approach - fouled!)
        "evaporator_refrigerant_pressure": [40.0] * 288,
        "chiller_power": [425.0] * 288,  # High power (0.85 kW/ton - degraded 30%)
        "cooling_load": [500.0] * 288,  # tons
    }
    return pd.DataFrame(data)


@pytest.fixture
def healthy_pump_data(sample_timestamps):
    """Generate healthy pump data."""
    data = {
        "timestamp": sample_timestamps,
        "vibration": [0.1] * 288,  # in/sec (low)
        "discharge_pressure": [50.0] * 288,  # psig
        "flow_rate": [1500.0] * 288,  # GPM
        "suction_pressure": [5.0] * 288,
        "water_temp": [85.0] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def pump_data_cavitation(sample_timestamps):
    """Generate pump data with cavitation."""
    data = {
        "timestamp": sample_timestamps,
        "vibration": [0.5] * 288,  # High vibration (cavitation signature)
        "discharge_pressure": [48.0, 52.0] * 144,  # Fluctuating ±2 psi
        "flow_rate": [1450.0, 1550.0] * 144,  # Fluctuating ±50 GPM
        "suction_pressure": [2.0] * 288,  # Low suction pressure
        "water_temp": [85.0] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def healthy_boiler_data(sample_timestamps):
    """Generate healthy boiler data."""
    # Create normal cycling pattern (3 cycles per hour)
    status_pattern = []
    for i in range(288):
        # Cycle every 20 samples (100 minutes)
        cycle_position = i % 20
        if cycle_position < 15:  # 75-minute run time
            status_pattern.append(1)  # ON
        else:
            status_pattern.append(0)  # OFF

    data = {
        "timestamp": sample_timestamps,
        "boiler_status": status_pattern,
        "hw_supply_temp": [180.0] * 288,
        "hw_return_temp": [160.0] * 288,
    }
    return pd.DataFrame(data)


@pytest.fixture
def boiler_data_short_cycling(sample_timestamps):
    """Generate boiler data with short cycling fault."""
    # Create excessive short cycling with simple alternating ON/OFF pattern
    # This creates maximum cycling frequency for the sample rate
    # Pattern: ON, OFF, ON, OFF... = 6 cycles per hour
    # All ON periods are 5 minutes (single sample groups)
    # With min_run_time=12 in test, these are all flagged as short
    # 50% of samples are ON with short run times (meets > 50% when combined with rounding)
    status_pattern = [1 if i % 2 == 0 else 0 for i in range(288)]

    data = {
        "timestamp": sample_timestamps,
        "boiler_status": status_pattern,
        "hw_supply_temp": [178.0, 182.0] * 144,  # Temperature instability
        "hw_return_temp": [160.0] * 288,
    }
    return pd.DataFrame(data)
