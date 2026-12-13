"""
AHU Outdoor Air Damper Stuck Closed Detection Rule.

This rule detects when the outdoor air (OA) damper fails to open when commanded
during economizer mode, missing free cooling opportunities and wasting energy.

Brick Schema Mapping:
- brick:Outside_Damper_Command
- brick:Mixed_Air_Temperature_Sensor
- brick:Return_Air_Temperature_Sensor
- brick:Outside_Air_Temperature_Sensor
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect outdoor air damper stuck closed in AHUs.

    The rule flags a fault when:
    1. OA damper is commanded to be significantly open (economizer active)
    2. Outdoor conditions are favorable for economizing
    3. Mixed air temperature remains close to return air temperature
    4. Temperature difference indicates little/no outdoor air mixing

    Args:
        data_df: DataFrame with damper command and temperature sensors
        params: Dictionary with parameters:
            - damper_command_threshold: Min OA damper command % to check (default: 50.0)
            - temp_diff_threshold: Max MAT-RAT difference indicating stuck (default: 2.0 degF)
            - economizer_high_limit: OAT above which economizing shouldn't occur (default: 65.0 degF)
            - min_oat_rat_diff: Min OAT-RAT difference for economizing (default: 5.0 degF)
            - min_duration_minutes: Minimum fault duration in minutes (default: 30)
        output_col: Name of the output column for fault flags

    Returns:
        DataFrame with added output_col (1 = fault detected, 0 = no fault)
    """
    # Extract parameters with defaults
    damper_command_threshold = params.get("damper_command_threshold", 50.0)
    temp_diff_threshold = params.get("temp_diff_threshold", 2.0)
    economizer_high_limit = params.get("economizer_high_limit", 65.0)
    min_oat_rat_diff = params.get("min_oat_rat_diff", 5.0)
    min_duration_minutes = params.get("min_duration_minutes", 30)

    # Get column names from params (ontology-agnostic)
    oa_damper_col = params.get("oa_damper_command", "oa_damper_command")
    mat_col = params.get("mixed_air_temp", "mixed_air_temp")
    rat_col = params.get("return_air_temp", "return_air_temp")
    oat_col = params.get("outdoor_air_temp", "outdoor_air_temp")

    # Validate required columns exist
    required_cols = [oa_damper_col, mat_col, rat_col, oat_col]
    missing_cols = [col for col in required_cols if col not in data_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Create a copy to avoid modifying original
    result_df = data_df.copy()

    # Calculate temperature differences
    result_df["mat_rat_diff"] = abs(result_df[mat_col] - result_df[rat_col])
    result_df["oat_rat_diff"] = result_df[rat_col] - result_df[oat_col]

    # Detect fault condition:
    # 1. Damper commanded open (economizer active)
    # 2. Outdoor conditions favorable (OAT below high limit and cooler than RAT)
    # 3. MAT remains close to RAT (damper not actually open)
    result_df[output_col] = (
        (result_df[oa_damper_col] >= damper_command_threshold)
        & (result_df[oat_col] < economizer_high_limit)
        & (result_df["oat_rat_diff"] >= min_oat_rat_diff)
        & (result_df["mat_rat_diff"] <= temp_diff_threshold)
    ).astype(int)

    # Apply minimum duration filter to reduce false positives
    if min_duration_minutes > 0:
        result_df[output_col] = _apply_duration_filter(
            result_df[output_col], min_duration_minutes, result_df.index
        )

    # Clean up intermediate columns
    result_df.drop(columns=["mat_rat_diff", "oat_rat_diff"], inplace=True)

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
    Generate a sample configuration for the OA damper stuck closed detection rule.

    Returns:
        Dictionary with sample configuration structure
    """
    return {
        "name": "AHU Outdoor Air Damper Stuck Closed Detection",
        "description": (
            "Detects when the outdoor air damper fails to open when commanded during "
            "economizer mode. This fault results in missed free cooling opportunities "
            "and significant energy waste."
        ),
        "version": "1.0.0",
        "equipment_type": "AHU",
        "brick_classes": [
            "brick:AHU",
            "brick:Damper",
            "brick:Outside_Damper_Command",
            "brick:Mixed_Air_Temperature_Sensor",
            "brick:Return_Air_Temperature_Sensor",
            "brick:Outside_Air_Temperature_Sensor",
        ],
        "params": {
            "damper_command_threshold": {
                "name": "Damper Command Threshold",
                "description": "Minimum OA damper command (%) to trigger fault check",
                "type": "float",
                "default": 50.0,
                "unit": "%",
                "min_value": 0.0,
                "max_value": 100.0,
            },
            "temp_diff_threshold": {
                "name": "Temperature Difference Threshold",
                "description": "Maximum MAT-RAT temperature difference indicating stuck damper",
                "type": "float",
                "default": 2.0,
                "unit": "degF",
                "min_value": 0.0,
            },
            "economizer_high_limit": {
                "name": "Economizer High Limit",
                "description": "Outdoor air temperature above which economizing should not occur",
                "type": "float",
                "default": 65.0,
                "unit": "degF",
            },
            "min_oat_rat_diff": {
                "name": "Minimum OAT-RAT Difference",
                "description": "Minimum temperature difference between RAT and OAT for economizing",
                "type": "float",
                "default": 5.0,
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
                "oa_damper_command": "ahu_01/oa_damper_cmd",
                "mixed_air_temp": "ahu_01/mixed_air_temp",
                "return_air_temp": "ahu_01/return_air_temp",
                "outdoor_air_temp": "ahu_01/outdoor_air_temp",
                "output_col": "ahu_01_oa_damper_stuck_closed",
                "params": {"economizer_high_limit": 68.0},
            }
        ],
    }
