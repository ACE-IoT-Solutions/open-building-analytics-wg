"""
AHU Stuck Outdoor Air Damper Detection Rule.

Detects when the outdoor air damper fails to respond to control commands,
preventing economizer operation.
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Execute the stuck outdoor air damper detection rule.

    Parameters:
    -----------
    data_df : pd.DataFrame
        Input DataFrame with time-series building data including:
        - outdoor_air_damper_cmd: OA damper command (0-100%)
        - return_air_damper_cmd: RA damper command (0-100%)
        - outdoor_air_temp: Outdoor air temperature
        - return_air_temp: Return air temperature
        - mixed_air_temp: Mixed air temperature
        - supply_fan_status: Supply fan status (0=off, 1=on)

    params : dict
        Rule parameters:
        - damper_variation_threshold: Minimum damper command variation (default: 20%)
        - mixed_air_tolerance: Allowed temperature deviation (default: 3.0 degF)
        - persistence_threshold: Number of consecutive readings (default: 12)

    output_col : str
        Name of the column to add with analysis results

    Returns:
    --------
    pd.DataFrame
        Input DataFrame with output_col added (1=fault detected, 0=no fault)
    """
    # Get parameters with defaults
    damper_variation_threshold = params.get("damper_variation_threshold", 20.0)
    mixed_air_tolerance = params.get("mixed_air_tolerance", 3.0)
    persistence_threshold = params.get("persistence_threshold", 12)

    # Copy the dataframe
    result_df = data_df.copy()

    # Initialize fault flag
    result_df["_temp_fault"] = 0

    # Calculate expected mixed air temperature based on damper positions
    # MAT_expected = (OA_damper% * OAT) + (RA_damper% * RAT)
    oa_fraction = result_df["outdoor_air_damper_cmd"] / 100.0
    ra_fraction = result_df["return_air_damper_cmd"] / 100.0

    # Normalize fractions if they don't sum to 1
    total_fraction = oa_fraction + ra_fraction
    total_fraction = total_fraction.replace(0, 1)  # Avoid division by zero
    oa_fraction = oa_fraction / total_fraction
    ra_fraction = ra_fraction / total_fraction

    result_df["_expected_mat"] = (
        oa_fraction * result_df["outdoor_air_temp"]
        + ra_fraction * result_df["return_air_temp"]
    )

    # Check if damper command is varying significantly (indicates modulation attempt)
    result_df["_damper_varying"] = False
    if len(result_df) >= persistence_threshold:
        damper_std = (
            result_df["outdoor_air_damper_cmd"]
            .rolling(window=persistence_threshold)
            .std()
        )
        result_df["_damper_varying"] = damper_std > damper_variation_threshold

    # Check conditions for stuck damper:
    # 1. Fan is running
    # 2. Damper commands are varying (system is trying to modulate)
    # 3. Measured mixed air temp doesn't match expected mixed air temp
    fan_running = result_df["supply_fan_status"] == 1
    temp_mismatch = (
        abs(result_df["mixed_air_temp"] - result_df["_expected_mat"])
        > mixed_air_tolerance
    )

    result_df.loc[
        fan_running & result_df["_damper_varying"] & temp_mismatch, "_temp_fault"
    ] = 1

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

    # Clean up temporary columns
    result_df = result_df.drop(
        columns=["_temp_fault", "_expected_mat", "_damper_varying"]
    )

    return result_df


def generate_sample_config() -> dict:
    """
    Generate a sample configuration for the stuck OA damper rule.

    Returns:
    --------
    dict
        Sample configuration showing expected inputs and parameters
    """
    return {
        "name": "AHU Stuck Outdoor Air Damper",
        "description": "Detects outdoor air dampers that fail to respond to control commands",
        "version": "1.0.0",
        "equipment_type": "AHU",
        "component": "Economizer Dampers",
        "fault_severity": "high",
        "params": {
            "damper_variation_threshold": {
                "name": "Damper Variation Threshold",
                "description": "Minimum standard deviation in damper command indicating modulation",
                "type": "float",
                "default": 20.0,
                "unit": "percent",
                "min_value": 5.0,
                "max_value": 50.0,
            },
            "mixed_air_tolerance": {
                "name": "Mixed Air Temperature Tolerance",
                "description": "Allowed deviation between expected and measured mixed air temp",
                "type": "float",
                "default": 3.0,
                "unit": "degF",
                "min_value": 1.0,
                "max_value": 10.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive readings required to confirm fault",
                "type": "int",
                "default": 12,
                "unit": "samples",
                "min_value": 1,
                "max_value": 288,
            },
        },
        "required_inputs": {
            "outdoor_air_damper_cmd": "brick:Outside_Damper_Command",
            "return_air_damper_cmd": "brick:Return_Damper_Command",
            "outdoor_air_temp": "brick:Outside_Air_Temperature_Sensor",
            "return_air_temp": "brick:Return_Air_Temperature_Sensor",
            "mixed_air_temp": "brick:Mixed_Air_Temperature_Sensor",
            "supply_fan_status": "brick:Supply_Fan_Status",
        },
        "sample_instance": {
            "outdoor_air_damper_cmd": "ahu_01_oa_damper_cmd",
            "return_air_damper_cmd": "ahu_01_ra_damper_cmd",
            "outdoor_air_temp": "ahu_01_outdoor_air_temp",
            "return_air_temp": "ahu_01_return_air_temp",
            "mixed_air_temp": "ahu_01_mixed_air_temp",
            "supply_fan_status": "ahu_01_supply_fan_status",
            "output_col": "ahu_01_stuck_oa_damper",
            "params": {},  # Use defaults
        },
    }
