"""
AHU Leaking Cooling Valve Detection Rule.

Detects when a cooling coil valve allows chilled water to pass through
even when commanded fully closed, based on ASHRAE Guideline 36 FDD methods.
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Execute the leaking cooling valve detection rule.

    Parameters:
    -----------
    data_df : pd.DataFrame
        Input DataFrame with time-series building data including:
        - cooling_valve_cmd: Cooling valve command (0-100%)
        - supply_air_temp: Supply air temperature
        - mixed_air_temp: Mixed air temperature
        - supply_fan_status: Supply fan status (0=off, 1=on)

    params : dict
        Rule parameters:
        - valve_closed_threshold: Maximum valve position to consider "closed" (default: 5%)
        - temp_diff_threshold: Minimum temperature drop indicating leak (default: 2.0 degF)
        - persistence_threshold: Number of consecutive readings to confirm fault (default: 6)

    output_col : str
        Name of the column to add with analysis results

    Returns:
    --------
    pd.DataFrame
        Input DataFrame with output_col added (1=fault detected, 0=no fault)
    """
    # Get parameters with defaults
    valve_closed_threshold = params.get("valve_closed_threshold", 5.0)
    temp_diff_threshold = params.get("temp_diff_threshold", 2.0)
    persistence_threshold = params.get("persistence_threshold", 6)

    # Copy the dataframe to avoid modifying the original
    result_df = data_df.copy()

    # Initialize fault flag
    result_df["_temp_fault"] = 0

    # Check conditions for leaking valve:
    # 1. Fan is running
    # 2. Valve is commanded closed (or nearly closed)
    # 3. Supply air temp is significantly lower than mixed air temp
    fan_running = result_df["supply_fan_status"] == 1
    valve_closed = result_df["cooling_valve_cmd"] <= valve_closed_threshold
    temp_drop = (
        result_df["mixed_air_temp"] - result_df["supply_air_temp"]
    ) > temp_diff_threshold

    # All conditions must be true
    result_df.loc[fan_running & valve_closed & temp_drop, "_temp_fault"] = 1

    # Apply persistence threshold - fault only if sustained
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
    Generate a sample configuration for the leaking cooling valve rule.

    Returns:
    --------
    dict
        Sample configuration showing expected inputs and parameters
    """
    return {
        "name": "AHU Leaking Cooling Valve",
        "description": "Detects cooling coil valves that leak chilled water when commanded closed",
        "version": "1.0.0",
        "equipment_type": "AHU",
        "component": "Cooling Coil",
        "fault_severity": "high",
        "params": {
            "valve_closed_threshold": {
                "name": "Valve Closed Threshold",
                "description": "Maximum valve position percentage to consider valve as closed",
                "type": "float",
                "default": 5.0,
                "unit": "percent",
                "min_value": 0.0,
                "max_value": 20.0,
            },
            "temp_diff_threshold": {
                "name": "Temperature Difference Threshold",
                "description": "Minimum temperature drop across coil indicating a leak",
                "type": "float",
                "default": 2.0,
                "unit": "degF",
                "min_value": 0.5,
                "max_value": 10.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive readings required to confirm fault",
                "type": "int",
                "default": 6,
                "unit": "samples",
                "min_value": 1,
                "max_value": 288,  # 24 hours at 5-minute intervals
            },
        },
        "required_inputs": {
            "cooling_valve_cmd": "brick:Cooling_Valve_Command",
            "supply_air_temp": "brick:Supply_Air_Temperature_Sensor",
            "mixed_air_temp": "brick:Mixed_Air_Temperature_Sensor",
            "supply_fan_status": "brick:Supply_Fan_Status",
        },
        "sample_instance": {
            "cooling_valve_cmd": "ahu_01_cooling_valve_cmd",
            "supply_air_temp": "ahu_01_supply_air_temp",
            "mixed_air_temp": "ahu_01_mixed_air_temp",
            "supply_fan_status": "ahu_01_supply_fan_status",
            "output_col": "ahu_01_leaking_cooling_valve",
            "params": {
                "valve_closed_threshold": 5.0,
                "temp_diff_threshold": 2.0,
                "persistence_threshold": 6,
            },
        },
    }
