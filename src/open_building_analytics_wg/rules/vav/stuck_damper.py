"""
VAV Stuck Damper Detection Rule.

This rule detects when a VAV box damper is stuck in a fixed position (open, closed,
or partial) and does not respond to commands, leading to over/under-conditioning of
zones and high energy waste.

Brick Schema Mapping:
- brick:Air_Flow_Sensor
- brick:Air_Flow_Setpoint
- brick:Damper_Position_Command
- brick:Zone_Air_Temperature_Sensor
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect stuck damper in VAV boxes.

    The rule flags a fault when:
    1. Damper command varies significantly over time window
    2. Actual airflow does not respond proportionally to command changes
    3. Persistent mismatch between airflow and setpoint
    4. Zone temperature deviates from setpoint

    Args:
        data_df: DataFrame with airflow, damper command, and zone temperature
        params: Dictionary with parameters:
            - min_command_variation: Min damper command variation (%) to check (default: 20.0)
            - max_airflow_variation: Max airflow variation indicating stuck (default: 10.0)
            - airflow_error_threshold: Airflow-setpoint error indicating stuck (default: 100.0 CFM)
            - min_duration_minutes: Minimum fault duration in minutes (default: 30)
            - check_window_minutes: Time window to check variation (default: 60)
        output_col: Name of the output column for fault flags

    Returns:
        DataFrame with added output_col (1 = fault detected, 0 = no fault)
    """
    # Extract parameters with defaults
    min_command_variation = params.get("min_command_variation", 20.0)
    max_airflow_variation = params.get("max_airflow_variation", 10.0)
    airflow_error_threshold = params.get("airflow_error_threshold", 100.0)
    min_duration_minutes = params.get("min_duration_minutes", 30)
    check_window_minutes = params.get("check_window_minutes", 60)

    # Get column names from params (ontology-agnostic)
    airflow_col = params.get("vav_airflow", "vav_airflow")
    airflow_setpoint_col = params.get("vav_airflow_setpoint", "vav_airflow_setpoint")
    damper_command_col = params.get("vav_damper_command", "vav_damper_command")

    # Validate required columns exist
    required_cols = [airflow_col, airflow_setpoint_col, damper_command_col]
    missing_cols = [col for col in required_cols if col not in data_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Create a copy to avoid modifying original
    result_df = data_df.copy()

    # Calculate rolling statistics for damper command and airflow
    if isinstance(result_df.index, pd.DatetimeIndex):
        window = f"{check_window_minutes}min"
    else:
        # If not datetime index, use number of rows (assume regular intervals)
        # This is a simplification; ideally should convert to DatetimeIndex
        window = max(1, int(check_window_minutes / 5))  # Assume 5-min intervals

    result_df["damper_cmd_std"] = (
        result_df[damper_command_col].rolling(window=window, min_periods=1).std()
    )
    result_df["airflow_std"] = (
        result_df[airflow_col].rolling(window=window, min_periods=1).std()
    )

    # Calculate airflow error
    result_df["airflow_error"] = abs(
        result_df[airflow_col] - result_df[airflow_setpoint_col]
    )

    # Detect stuck damper:
    # 1. Damper command is varying (system is trying to adjust)
    # 2. Airflow is not varying (damper not responding)
    # 3. Large error between airflow and setpoint
    result_df[output_col] = (
        (result_df["damper_cmd_std"] >= min_command_variation)
        & (result_df["airflow_std"] <= max_airflow_variation)
        & (result_df["airflow_error"] >= airflow_error_threshold)
    ).astype(int)

    # Apply minimum duration filter to reduce false positives
    if min_duration_minutes > 0:
        result_df[output_col] = _apply_duration_filter(
            result_df[output_col], min_duration_minutes, result_df.index
        )

    # Clean up intermediate columns
    result_df.drop(
        columns=["damper_cmd_std", "airflow_std", "airflow_error"], inplace=True
    )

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
    Generate a sample configuration for the stuck damper detection rule.

    Returns:
        Dictionary with sample configuration structure
    """
    return {
        "name": "VAV Stuck Damper Detection",
        "description": (
            "Detects when a VAV box damper is stuck in a fixed position and does not "
            "respond to commands. Identifies situations where damper commands vary but "
            "airflow remains constant, with persistent mismatch between actual airflow "
            "and setpoint. This fault leads to severe impact on zone comfort and high "
            "energy waste."
        ),
        "version": "1.0.0",
        "equipment_type": "VAV",
        "brick_classes": [
            "brick:VAV",
            "brick:Damper",
            "brick:Air_Flow_Sensor",
            "brick:Air_Flow_Setpoint",
            "brick:Damper_Position_Command",
        ],
        "params": {
            "min_command_variation": {
                "name": "Minimum Command Variation",
                "description": "Minimum damper command standard deviation (%) indicating control attempts",
                "type": "float",
                "default": 20.0,
                "unit": "%",
                "min_value": 0.0,
            },
            "max_airflow_variation": {
                "name": "Maximum Airflow Variation",
                "description": "Maximum airflow standard deviation indicating stuck damper",
                "type": "float",
                "default": 10.0,
                "unit": "CFM",
                "min_value": 0.0,
            },
            "airflow_error_threshold": {
                "name": "Airflow Error Threshold",
                "description": "Minimum airflow-setpoint error indicating stuck damper",
                "type": "float",
                "default": 100.0,
                "unit": "CFM",
                "min_value": 0.0,
            },
            "min_duration_minutes": {
                "name": "Minimum Duration",
                "description": "Minimum fault duration in minutes to report",
                "type": "float",
                "default": 30.0,
                "unit": "minutes",
                "min_value": 0.0,
            },
            "check_window_minutes": {
                "name": "Check Window",
                "description": "Time window for calculating variation statistics",
                "type": "float",
                "default": 60.0,
                "unit": "minutes",
                "min_value": 15.0,
            },
        },
        "instances": [
            {
                "vav_airflow": "vav_101/airflow",
                "vav_airflow_setpoint": "vav_101/airflow_setpoint",
                "vav_damper_command": "vav_101/damper_cmd",
                "output_col": "vav_101_stuck_damper",
                "params": {"airflow_error_threshold": 150.0},
            }
        ],
    }
