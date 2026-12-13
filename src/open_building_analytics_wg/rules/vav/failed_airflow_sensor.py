"""VAV Failed Airflow Sensor Detection.

Detects when the VAV airflow sensor incorrectly reports zero flow despite:
- Zone calling for heating/cooling
- Damper driven to 100% open
- Upstream AHU operating normally

This causes the controller to continuously drive the damper fully open trying
to meet a non-zero airflow setpoint, resulting in overcooling/overheating.

Fault Symptoms:
- Airflow sensor reads zero or very low
- Damper position at or near 100%
- Zone temperature deviating from setpoint
- Excessive airflow noise in space

Criticality: HIGH
Economic Impact: Severe comfort impact, high energy use
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect VAV failed airflow sensor (reading zero).

    Args:
        data_df: DataFrame with columns mapped via params:
            - vav_airflow: VAV airflow sensor (CFM)
            - vav_airflow_setpoint: VAV airflow setpoint (CFM)
            - damper_position: Damper position (%)
            - zone_temp: Zone temperature (°F)
            - zone_temp_setpoint: Zone temperature setpoint (°F)

        params: Dictionary with thresholds:
            - zero_airflow_threshold: Airflow below this is "zero" (CFM, default: 10.0)
            - min_airflow_setpoint: Setpoint must be above this (CFM, default: 50.0)
            - damper_open_threshold: Damper % indicating fully open (%, default: 95.0)
            - temp_deviation_threshold: Zone temp deviation indicating issue (°F, default: 3.0)
            - persistence_threshold: Number of consecutive samples (default: 12)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    airflow_col = params.get("vav_airflow_col", "vav_airflow")
    setpoint_col = params.get("vav_airflow_setpoint_col", "vav_airflow_setpoint")
    damper_col = params.get("damper_position_col", "damper_position")
    zone_temp_col = params.get("zone_temp_col", "zone_temp")
    zone_setpoint_col = params.get("zone_temp_setpoint_col", "zone_temp_setpoint")

    # Get thresholds
    zero_threshold = params.get("zero_airflow_threshold", 10.0)
    min_setpoint = params.get("min_airflow_setpoint", 50.0)
    damper_open_thresh = params.get("damper_open_threshold", 95.0)
    temp_dev_thresh = params.get("temp_deviation_threshold", 3.0)
    persistence = params.get("persistence_threshold", 12)

    # Extract data
    airflow = data_df[airflow_col]
    setpoint = data_df[setpoint_col]
    damper = data_df[damper_col]
    zone_temp = data_df[zone_temp_col]
    zone_setpoint = data_df[zone_setpoint_col]

    # Fault conditions:
    # 1. Airflow sensor reading zero/very low
    airflow_reading_zero = airflow < zero_threshold

    # 2. Controller calling for non-zero airflow
    calling_for_airflow = setpoint > min_setpoint

    # 3. Damper driven fully open (controller trying to get airflow)
    damper_fully_open = damper > damper_open_thresh

    # 4. Zone temperature not being met (confirming actual control problem)
    temp_deviation = abs(zone_temp - zone_setpoint)
    zone_temp_not_met = temp_deviation > temp_dev_thresh

    # All conditions must be true
    fault_condition = (
        airflow_reading_zero
        & calling_for_airflow
        & damper_fully_open
        & zone_temp_not_met
    )

    # Apply persistence threshold
    fault_persistent = (
        fault_condition.rolling(window=persistence, min_periods=persistence)
        .sum()
        .fillna(0)
        >= persistence
    )

    data_df[output_col] = fault_persistent.astype(int)

    return data_df


def generate_sample_config() -> dict:
    """
    Generate sample configuration for Failed Airflow Sensor detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "VAV Failed Airflow Sensor",
        "description": "Detects when VAV airflow sensor incorrectly reports zero flow despite zone demand",
        "version": "1.0.0",
        "equipment_type": "VAV",
        "component": "Airflow Sensor",
        "criticality": "high",
        "required_inputs": [
            "vav_airflow",
            "vav_airflow_setpoint",
            "damper_position",
            "zone_temp",
            "zone_temp_setpoint",
        ],
        "params": {
            "zero_airflow_threshold": {
                "name": "Zero Airflow Threshold",
                "description": "Airflow readings below this are considered zero",
                "type": "float",
                "default": 10.0,
                "unit": "CFM",
                "min": 0.0,
                "max": 100.0,
            },
            "min_airflow_setpoint": {
                "name": "Minimum Airflow Setpoint",
                "description": "Setpoint must exceed this to indicate demand",
                "type": "float",
                "default": 50.0,
                "unit": "CFM",
                "min": 10.0,
                "max": 200.0,
            },
            "damper_open_threshold": {
                "name": "Damper Open Threshold",
                "description": "Damper position indicating fully open",
                "type": "float",
                "default": 95.0,
                "unit": "percent",
                "min": 80.0,
                "max": 100.0,
            },
            "temp_deviation_threshold": {
                "name": "Temperature Deviation Threshold",
                "description": "Zone temp deviation indicating control issue",
                "type": "float",
                "default": 3.0,
                "unit": "degF",
                "min": 1.0,
                "max": 10.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive samples fault must persist",
                "type": "int",
                "default": 12,
                "unit": "samples",
                "min": 6,
                "max": 30,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:VAV",
            "required_points": {
                "vav_airflow": "brick:Air_Flow_Sensor",
                "vav_airflow_setpoint": "brick:Air_Flow_Setpoint",
                "damper_position": "brick:Damper_Position_Command",
                "zone_temp": "brick:Zone_Air_Temperature_Sensor",
                "zone_temp_setpoint": "brick:Zone_Air_Temperature_Setpoint",
            },
            "relationships": ["brick:VAV brick:feeds brick:HVAC_Zone"],
        },
        "fault_metadata": {
            "fault_code": "VAV_FAILED_AIRFLOW_SENSOR",
            "category": "sensor_fault",
            "can_suppress": [
                "VAV_STUCK_DAMPER",
                "VAV_DAMPER_HUNTING",
            ],  # Masks damper faults
            "masked_by": [],
            "causes": [
                "ZONE_OVERCOOLING",
                "ZONE_OVERHEATING",
                "OCCUPANT_DISCOMFORT",
            ],
            "estimated_energy_impact": "moderate - uncontrolled airflow",
            "comfort_impact": "high - zone temps not controlled",
            "maintenance_action": "Calibrate or replace airflow sensor",
        },
    }
