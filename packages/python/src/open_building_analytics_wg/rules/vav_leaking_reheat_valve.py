"""
VAV Leaking Reheat Valve Detection Rule.

Detects when a VAV reheat valve allows heating when commanded closed,
leading to simultaneous heating and cooling.
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Execute the leaking reheat valve detection rule.

    Parameters:
    -----------
    data_df : pd.DataFrame
        Input DataFrame with time-series building data including:
        - reheat_valve_cmd: Reheat valve command (0-100%)
        - discharge_air_temp: VAV discharge air temperature
        - supply_air_temp: AHU supply air temperature (VAV inlet)
        - vav_airflow: VAV airflow rate

    params : dict
        Rule parameters:
        - valve_closed_threshold: Maximum valve position to consider "closed" (default: 5%)
        - temp_rise_threshold: Minimum temperature rise indicating leak (default: 3.0 degF)
        - min_airflow: Minimum airflow to perform check (default: 100 CFM)
        - persistence_threshold: Number of consecutive readings (default: 6)

    output_col : str
        Name of the column to add with analysis results

    Returns:
    --------
    pd.DataFrame
        Input DataFrame with output_col added (1=fault detected, 0=no fault)
    """
    # Get parameters with defaults
    valve_closed_threshold = params.get("valve_closed_threshold", 5.0)
    temp_rise_threshold = params.get("temp_rise_threshold", 3.0)
    min_airflow = params.get("min_airflow", 100.0)
    persistence_threshold = params.get("persistence_threshold", 6)

    # Copy the dataframe
    result_df = data_df.copy()

    # Initialize fault flag
    result_df["_temp_fault"] = 0

    # Check conditions for leaking reheat valve:
    # 1. Valve is commanded closed (or nearly closed)
    # 2. There is sufficient airflow
    # 3. Discharge air temp is significantly higher than supply air temp
    valve_closed = result_df["reheat_valve_cmd"] <= valve_closed_threshold
    sufficient_airflow = result_df["vav_airflow"] >= min_airflow
    temp_rise = (
        result_df["discharge_air_temp"] - result_df["supply_air_temp"]
    ) > temp_rise_threshold

    # All conditions must be true
    result_df.loc[valve_closed & sufficient_airflow & temp_rise, "_temp_fault"] = 1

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
    Generate a sample configuration for the leaking reheat valve rule.

    Returns:
    --------
    dict
        Sample configuration showing expected inputs and parameters
    """
    return {
        "name": "VAV Leaking Reheat Valve",
        "description": "Detects reheat valves that leak when commanded closed",
        "version": "1.0.0",
        "equipment_type": "VAV",
        "component": "Reheat Coil",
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
            "temp_rise_threshold": {
                "name": "Temperature Rise Threshold",
                "description": "Minimum temperature rise across reheat coil indicating a leak",
                "type": "float",
                "default": 3.0,
                "unit": "degF",
                "min_value": 1.0,
                "max_value": 10.0,
            },
            "min_airflow": {
                "name": "Minimum Airflow",
                "description": "Minimum airflow required to perform the check",
                "type": "float",
                "default": 100.0,
                "unit": "CFM",
                "min_value": 0.0,
                "max_value": 1000.0,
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
            "reheat_valve_cmd": "brick:Reheat_Valve_Command",
            "discharge_air_temp": "brick:Discharge_Air_Temperature_Sensor",
            "supply_air_temp": "brick:Supply_Air_Temperature_Sensor",
            "vav_airflow": "brick:Air_Flow_Sensor",
        },
        "sample_instance": {
            "reheat_valve_cmd": "vav_101_reheat_valve_cmd",
            "discharge_air_temp": "vav_101_discharge_air_temp",
            "supply_air_temp": "ahu_01_supply_air_temp",
            "vav_airflow": "vav_101_airflow",
            "output_col": "vav_101_leaking_reheat_valve",
            "params": {},
        },
    }
