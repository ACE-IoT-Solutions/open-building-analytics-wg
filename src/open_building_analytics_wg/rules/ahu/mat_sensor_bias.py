"""
AHU Mixed Air Temperature Sensor Bias Detection Rule.

This rule detects when the mixed air temperature (MAT) sensor reads a value
consistently offset from the true temperature, which can cause improper economizer
or coil control and corrupt other FDD rules.

The detection uses physics-based validation: MAT should be between outdoor air
temperature (OAT) and return air temperature (RAT) when dampers are mixing.

Brick Schema Mapping:
- brick:Mixed_Air_Temperature_Sensor
- brick:Return_Air_Temperature_Sensor
- brick:Outside_Air_Temperature_Sensor
- brick:Outside_Damper_Command
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect mixed air temperature sensor bias in AHUs.

    The rule flags a fault when:
    1. OA damper is modulating (between min and max positions)
    2. MAT reading violates physics: MAT < min(OAT, RAT) or MAT > max(OAT, RAT)
    3. Violation persists for minimum duration

    This is a physics-based sanity check: when mixing outdoor and return air,
    the mixed air temperature must be between the two source temperatures.

    Args:
        data_df: DataFrame with temperature sensors and damper command
        params: Dictionary with parameters:
            - min_damper_position: Min OA damper % for mixing (default: 10.0)
            - max_damper_position: Max OA damper % for mixing (default: 90.0)
            - temp_tolerance: Temperature tolerance for violations (default: 1.0 degF)
            - min_duration_minutes: Minimum fault duration in minutes (default: 30)
        output_col: Name of the output column for fault flags

    Returns:
        DataFrame with added output_col (1 = fault detected, 0 = no fault)
    """
    # Extract parameters with defaults
    min_damper_position = params.get("min_damper_position", 10.0)
    max_damper_position = params.get("max_damper_position", 90.0)
    temp_tolerance = params.get("temp_tolerance", 1.0)
    min_duration_minutes = params.get("min_duration_minutes", 30)

    # Get column names from params (ontology-agnostic)
    mat_col = params.get("mixed_air_temp", "mixed_air_temp")
    rat_col = params.get("return_air_temp", "return_air_temp")
    oat_col = params.get("outdoor_air_temp", "outdoor_air_temp")
    oa_damper_col = params.get("oa_damper_command", "oa_damper_command")

    # Validate required columns exist
    required_cols = [mat_col, rat_col, oat_col, oa_damper_col]
    missing_cols = [col for col in required_cols if col not in data_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Create a copy to avoid modifying original
    result_df = data_df.copy()

    # Calculate expected MAT bounds (with tolerance)
    result_df["min_expected_temp"] = (
        result_df[[oat_col, rat_col]].min(axis=1) - temp_tolerance
    )
    result_df["max_expected_temp"] = (
        result_df[[oat_col, rat_col]].max(axis=1) + temp_tolerance
    )

    # Detect violations: MAT outside expected bounds during mixing
    result_df["mat_violation"] = (
        result_df[mat_col] < result_df["min_expected_temp"]
    ) | (result_df[mat_col] > result_df["max_expected_temp"])

    # Only check when damper is in mixing mode (not fully open or closed)
    result_df["damper_mixing"] = (result_df[oa_damper_col] >= min_damper_position) & (
        result_df[oa_damper_col] <= max_damper_position
    )

    # Fault condition: violation during mixing
    result_df[output_col] = (
        result_df["mat_violation"] & result_df["damper_mixing"]
    ).astype(int)

    # Apply minimum duration filter to reduce false positives
    if min_duration_minutes > 0:
        result_df[output_col] = _apply_duration_filter(
            result_df[output_col], min_duration_minutes, result_df.index
        )

    # Clean up intermediate columns
    result_df.drop(
        columns=[
            "min_expected_temp",
            "max_expected_temp",
            "mat_violation",
            "damper_mixing",
        ],
        inplace=True,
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
    Generate a sample configuration for the MAT sensor bias detection rule.

    Returns:
        Dictionary with sample configuration structure
    """
    return {
        "name": "AHU Mixed Air Temperature Sensor Bias Detection",
        "description": (
            "Detects when the mixed air temperature sensor reads a value consistently "
            "offset from the true temperature. Uses physics-based validation: MAT must "
            "be between OAT and RAT when dampers are mixing. Sensor bias can disable "
            "economizer operation or cause excessive heating/cooling, and corrupts other "
            "FDD rules that depend on accurate MAT readings."
        ),
        "version": "1.0.0",
        "equipment_type": "AHU",
        "brick_classes": [
            "brick:AHU",
            "brick:Mixed_Air_Temperature_Sensor",
            "brick:Return_Air_Temperature_Sensor",
            "brick:Outside_Air_Temperature_Sensor",
            "brick:Outside_Damper_Command",
        ],
        "params": {
            "min_damper_position": {
                "name": "Minimum Damper Position",
                "description": "Minimum OA damper position (%) to consider as mixing mode",
                "type": "float",
                "default": 10.0,
                "unit": "%",
                "min_value": 0.0,
                "max_value": 50.0,
            },
            "max_damper_position": {
                "name": "Maximum Damper Position",
                "description": "Maximum OA damper position (%) to consider as mixing mode",
                "type": "float",
                "default": 90.0,
                "unit": "%",
                "min_value": 50.0,
                "max_value": 100.0,
            },
            "temp_tolerance": {
                "name": "Temperature Tolerance",
                "description": "Temperature tolerance for physics violations",
                "type": "float",
                "default": 1.0,
                "unit": "degF",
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
        },
        "instances": [
            {
                "mixed_air_temp": "ahu_01/mixed_air_temp",
                "return_air_temp": "ahu_01/return_air_temp",
                "outdoor_air_temp": "ahu_01/outdoor_air_temp",
                "oa_damper_command": "ahu_01/oa_damper_cmd",
                "output_col": "ahu_01_mat_sensor_bias",
                "params": {"temp_tolerance": 2.0},
            }
        ],
    }
