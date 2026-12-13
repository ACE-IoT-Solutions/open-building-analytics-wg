"""
VAV Leaking Reheat Valve Detection Rule.

This rule detects when a VAV box reheat valve (hydronic or electric) allows heating
to occur even when it is not commanded, leading to simultaneous heating and cooling
and significant energy waste.

Brick Schema Mapping:
- brick:Discharge_Air_Temperature_Sensor
- brick:Air_Flow_Sensor
- brick:Reheat_Valve_Command (or Electric_Reheat_Stage_Command)
- brick:Supply_Air_Temperature_Sensor (from upstream AHU)
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect leaking reheat valve in VAV boxes.

    The rule flags a fault when:
    1. Reheat valve/stage is commanded off (0% or stage 0)
    2. Airflow is present (VAV is serving the zone)
    3. Discharge air temperature is significantly higher than supply air temperature
    4. Temperature rise indicates unintended heating

    Args:
        data_df: DataFrame with temperatures, airflow, and reheat command
        params: Dictionary with parameters:
            - reheat_command_threshold: Max reheat command considered "off" (default: 5.0)
            - temp_rise_threshold: Min DAT-SAT difference indicating leak (default: 3.0 degF)
            - min_airflow: Minimum airflow to check for leak (default: 50.0 CFM)
            - min_duration_minutes: Minimum fault duration in minutes (default: 20)
        output_col: Name of the output column for fault flags

    Returns:
        DataFrame with added output_col (1 = fault detected, 0 = no fault)
    """
    # Extract parameters with defaults
    reheat_command_threshold = params.get("reheat_command_threshold", 5.0)
    temp_rise_threshold = params.get("temp_rise_threshold", 3.0)
    min_airflow = params.get("min_airflow", 50.0)
    min_duration_minutes = params.get("min_duration_minutes", 20)

    # Get column names from params (ontology-agnostic)
    dat_col = params.get("discharge_air_temp", "discharge_air_temp")
    airflow_col = params.get("vav_airflow", "vav_airflow")
    reheat_cmd_col = params.get("reheat_command", "reheat_command")
    sat_col = params.get("supply_air_temp", "supply_air_temp")

    # Validate required columns exist
    required_cols = [dat_col, airflow_col, reheat_cmd_col, sat_col]
    missing_cols = [col for col in required_cols if col not in data_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Create a copy to avoid modifying original
    result_df = data_df.copy()

    # Calculate temperature rise across VAV box
    result_df["temp_rise"] = result_df[dat_col] - result_df[sat_col]

    # Detect fault condition:
    # 1. Reheat commanded off
    # 2. Airflow present
    # 3. Significant temperature rise indicates unintended heating
    result_df[output_col] = (
        (result_df[reheat_cmd_col] <= reheat_command_threshold)
        & (result_df[airflow_col] >= min_airflow)
        & (result_df["temp_rise"] >= temp_rise_threshold)
    ).astype(int)

    # Apply minimum duration filter to reduce false positives
    if min_duration_minutes > 0:
        result_df[output_col] = _apply_duration_filter(
            result_df[output_col], min_duration_minutes, result_df.index
        )

    # Clean up intermediate columns
    result_df.drop(columns=["temp_rise"], inplace=True)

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
    Generate a sample configuration for the leaking reheat valve detection rule.

    Returns:
        Dictionary with sample configuration structure
    """
    return {
        "name": "VAV Leaking Reheat Valve Detection",
        "description": (
            "Detects when a VAV box reheat valve (hydronic or electric) allows heating "
            "to occur even when it is not commanded. This condition often goes unnoticed "
            "by the control system, which simply commands more cooling from the AHU to "
            "compensate, leading to a classic case of simultaneous heating and cooling - "
            "a significant source of energy waste."
        ),
        "version": "1.0.0",
        "equipment_type": "VAV",
        "brick_classes": [
            "brick:VAV",
            "brick:Reheat_Coil",
            "brick:Discharge_Air_Temperature_Sensor",
            "brick:Air_Flow_Sensor",
            "brick:Reheat_Valve_Command",
            "brick:Supply_Air_Temperature_Sensor",
        ],
        "params": {
            "reheat_command_threshold": {
                "name": "Reheat Command Threshold",
                "description": "Maximum reheat command (%) considered 'off'",
                "type": "float",
                "default": 5.0,
                "unit": "%",
                "min_value": 0.0,
                "max_value": 20.0,
            },
            "temp_rise_threshold": {
                "name": "Temperature Rise Threshold",
                "description": "Minimum DAT-SAT temperature rise indicating a leak",
                "type": "float",
                "default": 3.0,
                "unit": "degF",
                "min_value": 0.0,
            },
            "min_airflow": {
                "name": "Minimum Airflow",
                "description": "Minimum airflow to consider for leak detection",
                "type": "float",
                "default": 50.0,
                "unit": "CFM",
                "min_value": 0.0,
            },
            "min_duration_minutes": {
                "name": "Minimum Duration",
                "description": "Minimum fault duration in minutes to report",
                "type": "float",
                "default": 20.0,
                "unit": "minutes",
                "min_value": 0.0,
            },
        },
        "instances": [
            {
                "discharge_air_temp": "vav_101/discharge_air_temp",
                "vav_airflow": "vav_101/airflow",
                "reheat_command": "vav_101/reheat_valve_cmd",
                "supply_air_temp": "ahu_01/supply_air_temp",
                "output_col": "vav_101_leaking_reheat_valve",
                "params": {"temp_rise_threshold": 4.0},
            }
        ],
    }
