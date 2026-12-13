"""
AHU Leaking Cooling Coil Valve Detection Rule.

This rule detects when the cooling coil valve allows chilled water to pass through
even when commanded fully closed, leading to overcooling and potential simultaneous
heating/cooling, which is a major source of energy waste.

Brick Schema Mapping:
- brick:Cooling_Valve_Command
- brick:Supply_Air_Temperature_Sensor
- brick:Mixed_Air_Temperature_Sensor
- brick:Supply_Fan_Status
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect leaking cooling coil valve in AHUs.

    The rule flags a fault when:
    1. Cooling valve is commanded closed (0% or near 0%)
    2. Supply fan is running
    3. Supply air temperature is consistently lower than mixed air temperature
    4. Temperature difference indicates unintended cooling

    Args:
        data_df: DataFrame with valve command, temperatures, and fan status
        params: Dictionary with parameters:
            - valve_command_threshold: Max valve command % considered "closed" (default: 5.0)
            - temp_diff_threshold: Min SAT-MAT difference indicating leak (default: 2.0 degF)
            - min_duration_minutes: Minimum fault duration in minutes (default: 20)
            - require_fan_on: Require fan to be on for fault detection (default: True)
        output_col: Name of the output column for fault flags

    Returns:
        DataFrame with added output_col (1 = fault detected, 0 = no fault)
    """
    # Extract parameters with defaults
    valve_command_threshold = params.get("valve_command_threshold", 5.0)
    temp_diff_threshold = params.get("temp_diff_threshold", 2.0)
    min_duration_minutes = params.get("min_duration_minutes", 20)
    require_fan_on = params.get("require_fan_on", True)

    # Get column names from params (ontology-agnostic)
    cooling_valve_col = params.get("cooling_valve_command", "cooling_valve_command")
    sat_col = params.get("supply_air_temp", "supply_air_temp")
    mat_col = params.get("mixed_air_temp", "mixed_air_temp")
    fan_status_col = params.get("supply_fan_status", "supply_fan_status")

    # Validate required columns exist
    required_cols = [cooling_valve_col, sat_col, mat_col]
    if require_fan_on:
        required_cols.append(fan_status_col)

    missing_cols = [col for col in required_cols if col not in data_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Create a copy to avoid modifying original
    result_df = data_df.copy()

    # Calculate temperature difference (negative means SAT < MAT, i.e., cooling occurred)
    result_df["temp_diff"] = result_df[sat_col] - result_df[mat_col]

    # Build fault condition
    fault_condition = (result_df[cooling_valve_col] <= valve_command_threshold) & (
        result_df["temp_diff"] <= -temp_diff_threshold
    )

    # Add fan status check if required
    if require_fan_on and fan_status_col in result_df.columns:
        # Assume fan status is 1 for ON, 0 for OFF
        fault_condition = fault_condition & (result_df[fan_status_col] == 1)

    result_df[output_col] = fault_condition.astype(int)

    # Apply minimum duration filter to reduce false positives
    if min_duration_minutes > 0:
        result_df[output_col] = _apply_duration_filter(
            result_df[output_col], min_duration_minutes, result_df.index
        )

    # Clean up intermediate columns
    result_df.drop(columns=["temp_diff"], inplace=True)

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
    Generate a sample configuration for the leaking cooling valve detection rule.

    Returns:
        Dictionary with sample configuration structure
    """
    return {
        "name": "AHU Leaking Cooling Coil Valve Detection",
        "description": (
            "Detects when the cooling coil valve allows chilled water to pass through "
            "even when commanded fully closed. This leads to overcooling and often forces "
            "downstream reheat systems to compensate, resulting in simultaneous heating "
            "and cooling - a major source of energy waste."
        ),
        "version": "1.0.0",
        "equipment_type": "AHU",
        "brick_classes": [
            "brick:AHU",
            "brick:Cooling_Coil",
            "brick:Cooling_Valve_Command",
            "brick:Supply_Air_Temperature_Sensor",
            "brick:Mixed_Air_Temperature_Sensor",
            "brick:Supply_Fan_Status",
        ],
        "params": {
            "valve_command_threshold": {
                "name": "Valve Command Threshold",
                "description": "Maximum valve command (%) considered 'closed'",
                "type": "float",
                "default": 5.0,
                "unit": "%",
                "min_value": 0.0,
                "max_value": 20.0,
            },
            "temp_diff_threshold": {
                "name": "Temperature Difference Threshold",
                "description": "Minimum SAT-MAT difference indicating a leak (negative = cooling)",
                "type": "float",
                "default": 2.0,
                "unit": "degF",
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
            "require_fan_on": {
                "name": "Require Fan On",
                "description": "Only detect fault when supply fan is running",
                "type": "bool",
                "default": True,
            },
        },
        "instances": [
            {
                "cooling_valve_command": "ahu_01/cooling_valve_cmd",
                "supply_air_temp": "ahu_01/supply_air_temp",
                "mixed_air_temp": "ahu_01/mixed_air_temp",
                "supply_fan_status": "ahu_01/supply_fan_status",
                "output_col": "ahu_01_leaking_cooling_valve",
                "params": {"temp_diff_threshold": 3.0},
            }
        ],
    }
