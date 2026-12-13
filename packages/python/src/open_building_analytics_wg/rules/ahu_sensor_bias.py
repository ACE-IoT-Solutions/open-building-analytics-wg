"""
AHU Mixed Air Temperature Sensor Bias Detection Rule.

Detects when the mixed air temperature sensor is reporting physically
impossible values based on energy balance principles.
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Execute the MAT sensor bias detection rule.

    Parameters:
    -----------
    data_df : pd.DataFrame
        Input DataFrame with time-series building data including:
        - outdoor_air_temp: Outdoor air temperature
        - return_air_temp: Return air temperature
        - mixed_air_temp: Mixed air temperature
        - supply_fan_status: Supply fan status (0=off, 1=on)

    params : dict
        Rule parameters:
        - tolerance: Temperature tolerance for physical check (default: 1.0 degF)
        - persistence_threshold: Number of consecutive readings (default: 6)

    output_col : str
        Name of the column to add with analysis results

    Returns:
    --------
    pd.DataFrame
        Input DataFrame with output_col added (1=fault detected, 0=no fault)
    """
    # Get parameters with defaults
    tolerance = params.get("tolerance", 1.0)
    persistence_threshold = params.get("persistence_threshold", 6)

    # Copy the dataframe
    result_df = data_df.copy()

    # Initialize fault flag
    result_df["_temp_fault"] = 0

    # Physical sanity check: MAT should be between OAT and RAT
    # With some tolerance for sensor accuracy
    min_temp = (
        result_df[["outdoor_air_temp", "return_air_temp"]].min(axis=1) - tolerance
    )
    max_temp = (
        result_df[["outdoor_air_temp", "return_air_temp"]].max(axis=1) + tolerance
    )

    # Check conditions:
    # 1. Fan is running
    # 2. MAT is outside the physically possible range
    fan_running = result_df["supply_fan_status"] == 1
    mat_out_of_range = (result_df["mixed_air_temp"] < min_temp) | (
        result_df["mixed_air_temp"] > max_temp
    )

    result_df.loc[fan_running & mat_out_of_range, "_temp_fault"] = 1

    # Apply persistence threshold
    if persistence_threshold > 1:
        result_df["_rolling_sum"] = (
            result_df["_temp_fault"]
            .rolling(window=persistence_threshold, min_periods=persistence_threshold)
            .sum()
        )
        result_df[output_col] = (
            result_df["_rolling_sum"] >= persistence_threshold
        ).astype(int)
        result_df = result_df.drop(columns=["_rolling_sum"])
    else:
        result_df[output_col] = result_df["_temp_fault"]

    result_df = result_df.drop(columns=["_temp_fault"])

    return result_df


def generate_sample_config() -> dict:
    """
    Generate a sample configuration for the MAT sensor bias rule.

    Returns:
    --------
    dict
        Sample configuration showing expected inputs and parameters
    """
    return {
        "name": "AHU Mixed Air Temperature Sensor Bias",
        "description": "Detects mixed air temperature sensors reporting physically impossible values",
        "version": "1.0.0",
        "equipment_type": "AHU",
        "component": "Sensors",
        "fault_severity": "high",
        "params": {
            "tolerance": {
                "name": "Temperature Tolerance",
                "description": "Allowed temperature deviation for sensor accuracy",
                "type": "float",
                "default": 1.0,
                "unit": "degF",
                "min_value": 0.5,
                "max_value": 5.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive readings required to confirm fault",
                "type": "int",
                "default": 6,
                "unit": "samples",
                "min_value": 1,
                "max_value": 288,
            },
        },
        "required_inputs": {
            "outdoor_air_temp": "brick:Outside_Air_Temperature_Sensor",
            "return_air_temp": "brick:Return_Air_Temperature_Sensor",
            "mixed_air_temp": "brick:Mixed_Air_Temperature_Sensor",
            "supply_fan_status": "brick:Supply_Fan_Status",
        },
        "sample_instance": {
            "outdoor_air_temp": "ahu_01_outdoor_air_temp",
            "return_air_temp": "ahu_01_return_air_temp",
            "mixed_air_temp": "ahu_01_mixed_air_temp",
            "supply_fan_status": "ahu_01_supply_fan_status",
            "output_col": "ahu_01_mat_sensor_bias",
            "params": {"tolerance": 1.0, "persistence_threshold": 6},
        },
    }
