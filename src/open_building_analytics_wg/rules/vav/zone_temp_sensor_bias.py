"""
VAV Zone Temperature Sensor Bias Detection Rule.

This rule detects when a zone temperature sensor reads a value consistently offset
from the true temperature, leading to chronic over/under-conditioning and occupant
discomfort even when the BMS indicates the temperature is at setpoint.

Brick Schema Mapping:
- brick:Zone_Air_Temperature_Sensor
- brick:Zone_Air_Temperature_Setpoint
- brick:Air_Flow_Setpoint
- brick:Damper_Position_Command
"""

import pandas as pd
import numpy as np


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect zone temperature sensor bias in VAV boxes.

    The rule flags a fault when:
    1. Zone temperature closely tracks setpoint (suggesting good control)
    2. Control actions are extreme/illogical (damper fully open/closed, max heating/cooling)
    3. Pattern suggests sensor is biased, causing control to compensate incorrectly

    This rule identifies situations where the sensor appears to the control system
    to be at setpoint, but extreme control actions suggest the actual zone condition
    is far from comfortable.

    Args:
        data_df: DataFrame with zone temperature, setpoint, and control signals
        params: Dictionary with parameters:
            - temp_error_threshold: Max zone temp error indicating "at setpoint" (default: 1.0 degF)
            - damper_extreme_threshold: Damper % considered extreme (default: 95.0)
            - airflow_extreme_ratio: Airflow/setpoint ratio indicating extreme (default: 1.5)
            - min_duration_minutes: Minimum fault duration in minutes (default: 60)
        output_col: Name of the output column for fault flags

    Returns:
        DataFrame with added output_col (1 = fault detected, 0 = no fault)
    """
    # Extract parameters with defaults
    temp_error_threshold = params.get("temp_error_threshold", 1.0)
    damper_extreme_threshold = params.get("damper_extreme_threshold", 95.0)
    airflow_extreme_ratio = params.get("airflow_extreme_ratio", 1.5)
    min_duration_minutes = params.get("min_duration_minutes", 60)

    # Get column names from params (ontology-agnostic)
    zone_temp_col = params.get("zone_temp", "zone_temp")
    zone_temp_sp_col = params.get("zone_temp_setpoint", "zone_temp_setpoint")
    airflow_col = params.get("vav_airflow", "vav_airflow")
    airflow_sp_col = params.get("vav_airflow_setpoint", "vav_airflow_setpoint")
    damper_cmd_col = params.get("vav_damper_command", "vav_damper_command")

    # Validate required columns exist
    required_cols = [zone_temp_col, zone_temp_sp_col, damper_cmd_col]
    missing_cols = [col for col in required_cols if col not in data_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Create a copy to avoid modifying original
    result_df = data_df.copy()

    # Calculate zone temperature error
    result_df["temp_error"] = abs(
        result_df[zone_temp_col] - result_df[zone_temp_sp_col]
    )

    # Check if zone appears to be "at setpoint" (low error)
    result_df["appears_satisfied"] = result_df["temp_error"] <= temp_error_threshold

    # Check for extreme control actions
    result_df["damper_extreme"] = (
        result_df[damper_cmd_col] >= damper_extreme_threshold
    ) | (result_df[damper_cmd_col] <= (100 - damper_extreme_threshold))

    # Check for extreme airflow if available
    result_df["airflow_extreme"] = False
    if airflow_col in result_df.columns and airflow_sp_col in result_df.columns:
        result_df["airflow_ratio"] = result_df[airflow_col] / result_df[
            airflow_sp_col
        ].replace(0, np.nan)
        result_df["airflow_extreme"] = (
            result_df["airflow_ratio"] >= airflow_extreme_ratio
        ) | (result_df["airflow_ratio"] <= 1.0 / airflow_extreme_ratio)

    # Detect fault: Zone appears satisfied but control is extreme
    result_df[output_col] = (
        result_df["appears_satisfied"]
        & (result_df["damper_extreme"] | result_df["airflow_extreme"])
    ).astype(int)

    # Apply minimum duration filter to reduce false positives
    if min_duration_minutes > 0:
        result_df[output_col] = _apply_duration_filter(
            result_df[output_col], min_duration_minutes, result_df.index
        )

    # Clean up intermediate columns
    cleanup_cols = [
        "temp_error",
        "appears_satisfied",
        "damper_extreme",
        "airflow_extreme",
    ]
    if "airflow_ratio" in result_df.columns:
        cleanup_cols.append("airflow_ratio")
    result_df.drop(columns=cleanup_cols, inplace=True)

    return result_df


def _apply_duration_filter(
    fault_series: pd.Series, min_duration_minutes: float, index: pd.Index
) -> pd.Series:
    """
    Filter faults to only those persisting for minimum duration.

    Args:
        fault_series: Series of fault flags (0 or 1)
        min_duration_minutes: Minimum duration in minutes
        index: Time index of the series

    Returns:
        Filtered fault series
    """
    if not isinstance(index, pd.DatetimeIndex):
        return fault_series

    fault_groups = (fault_series != fault_series.shift()).cumsum()

    def check_duration(group):
        if group.iloc[0] == 0:
            return group
        duration = (group.index[-1] - group.index[0]).total_seconds() / 60
        if duration >= min_duration_minutes:
            return group
        return pd.Series(0, index=group.index)

    return fault_series.groupby(fault_groups).transform(check_duration)


def generate_sample_config() -> dict:
    """
    Generate a sample configuration for the zone temp sensor bias detection rule.

    Returns:
        Dictionary with sample configuration structure
    """
    return {
        "name": "VAV Zone Temperature Sensor Bias Detection",
        "description": (
            "Detects when a zone temperature sensor reads a value consistently offset "
            "from the true temperature. Identifies situations where the sensor appears "
            "to show the zone at setpoint (low error), but extreme control actions "
            "(damper fully open/closed, excessive airflow) suggest the actual zone "
            "condition is far from comfortable. This leads to chronic occupant discomfort "
            "and moderate energy waste."
        ),
        "version": "1.0.0",
        "equipment_type": "VAV",
        "brick_classes": [
            "brick:VAV",
            "brick:HVAC_Zone",
            "brick:Zone_Air_Temperature_Sensor",
            "brick:Zone_Air_Temperature_Setpoint",
            "brick:Air_Flow_Sensor",
            "brick:Air_Flow_Setpoint",
            "brick:Damper_Position_Command",
        ],
        "params": {
            "temp_error_threshold": {
                "name": "Temperature Error Threshold",
                "description": "Maximum zone temperature error considered 'at setpoint'",
                "type": "float",
                "default": 1.0,
                "unit": "degF",
                "min_value": 0.0,
            },
            "damper_extreme_threshold": {
                "name": "Damper Extreme Threshold",
                "description": "Damper position (%) considered extreme (high or low)",
                "type": "float",
                "default": 95.0,
                "unit": "%",
                "min_value": 80.0,
                "max_value": 100.0,
            },
            "airflow_extreme_ratio": {
                "name": "Airflow Extreme Ratio",
                "description": "Airflow/setpoint ratio considered extreme",
                "type": "float",
                "default": 1.5,
                "unit": "ratio",
                "min_value": 1.2,
            },
            "min_duration_minutes": {
                "name": "Minimum Duration",
                "description": "Minimum fault duration in minutes to report",
                "type": "float",
                "default": 60.0,
                "unit": "minutes",
                "min_value": 0.0,
            },
        },
        "instances": [
            {
                "zone_temp": "vav_101/zone_temp",
                "zone_temp_setpoint": "vav_101/zone_temp_setpoint",
                "vav_airflow": "vav_101/airflow",
                "vav_airflow_setpoint": "vav_101/airflow_setpoint",
                "vav_damper_command": "vav_101/damper_cmd",
                "output_col": "vav_101_zone_temp_sensor_bias",
                "params": {"temp_error_threshold": 1.5},
            }
        ],
    }
