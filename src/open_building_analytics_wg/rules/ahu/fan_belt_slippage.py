"""
AHU Fan Belt Slippage Detection Rule.

This rule detects when the fan belt connecting the motor to the fan is loose,
causing the fan to spin slower than commanded. Symptoms include a mismatch
between high fan speed command and low supply airflow/pressure.

Brick Schema Mapping:
- brick:Supply_Fan_VFD_Speed_Command
- brick:Supply_Air_Flow_Sensor
- brick:Duct_Static_Pressure_Sensor
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect fan belt slippage in AHU supply fans.

    The rule flags a fault when:
    1. Fan speed command is above a threshold
    2. Supply airflow is below expected value for the fan speed
    3. Static pressure is below expected value for the fan speed

    Args:
        data_df: DataFrame with columns for fan speed command, airflow, and static pressure
        params: Dictionary with parameters:
            - speed_threshold: Minimum fan speed (%) to trigger check (default: 50.0)
            - airflow_ratio_threshold: Min ratio of actual/expected airflow (default: 0.75)
            - pressure_ratio_threshold: Min ratio of actual/expected pressure (default: 0.75)
            - design_airflow: Design airflow at 100% fan speed (CFM)
            - design_pressure: Design static pressure at 100% fan speed (in. w.g.)
            - min_duration_minutes: Minimum fault duration in minutes (default: 15)
        output_col: Name of the output column for fault flags

    Returns:
        DataFrame with added output_col (1 = fault detected, 0 = no fault)
    """
    # Extract parameters with defaults
    speed_threshold = params.get("speed_threshold", 50.0)
    airflow_ratio_threshold = params.get("airflow_ratio_threshold", 0.75)
    pressure_ratio_threshold = params.get("pressure_ratio_threshold", 0.75)
    design_airflow = params.get("design_airflow")
    design_pressure = params.get("design_pressure")
    min_duration_minutes = params.get("min_duration_minutes", 15)

    # Validate required parameters
    if design_airflow is None or design_pressure is None:
        raise ValueError("design_airflow and design_pressure are required parameters")

    # Get column names from params (ontology-agnostic)
    speed_col = params.get("fan_speed_command", "fan_speed_command")
    airflow_col = params.get("supply_airflow", "supply_airflow")
    pressure_col = params.get("static_pressure", "static_pressure")

    # Validate required columns exist
    required_cols = [speed_col, airflow_col, pressure_col]
    missing_cols = [col for col in required_cols if col not in data_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Create a copy to avoid modifying original
    result_df = data_df.copy()

    # Calculate expected airflow and pressure based on fan speed
    # Using fan affinity laws: Flow ∝ Speed, Pressure ∝ Speed²
    result_df["expected_airflow"] = (result_df[speed_col] / 100.0) * design_airflow
    result_df["expected_pressure"] = (
        (result_df[speed_col] / 100.0) ** 2
    ) * design_pressure

    # Calculate actual/expected ratios
    result_df["airflow_ratio"] = result_df[airflow_col] / result_df["expected_airflow"]
    result_df["pressure_ratio"] = (
        result_df[pressure_col] / result_df["expected_pressure"]
    )

    # Detect fault condition
    result_df[output_col] = (
        (result_df[speed_col] >= speed_threshold)
        & (
            (result_df["airflow_ratio"] < airflow_ratio_threshold)
            | (result_df["pressure_ratio"] < pressure_ratio_threshold)
        )
    ).astype(int)

    # Apply minimum duration filter to reduce false positives
    if min_duration_minutes > 0:
        result_df[output_col] = _apply_duration_filter(
            result_df[output_col], min_duration_minutes, result_df.index
        )

    # Clean up intermediate columns
    result_df.drop(
        columns=[
            "expected_airflow",
            "expected_pressure",
            "airflow_ratio",
            "pressure_ratio",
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
        # Can't apply duration filter without time information
        return fault_series

    # Identify fault runs (consecutive 1s)
    fault_groups = (fault_series != fault_series.shift()).cumsum()

    # Calculate duration of each run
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
    Generate a sample configuration for the fan belt slippage detection rule.

    Returns:
        Dictionary with sample configuration structure
    """
    return {
        "name": "AHU Fan Belt Slippage Detection",
        "description": (
            "Detects when the fan belt is loose, causing the fan to spin slower than "
            "commanded. Identifies mismatch between high fan speed command and low "
            "supply airflow or static pressure."
        ),
        "version": "1.0.0",
        "equipment_type": "AHU",
        "brick_classes": [
            "brick:AHU",
            "brick:Supply_Fan",
            "brick:Supply_Fan_VFD_Speed_Command",
            "brick:Supply_Air_Flow_Sensor",
            "brick:Duct_Static_Pressure_Sensor",
        ],
        "params": {
            "speed_threshold": {
                "name": "Fan Speed Threshold",
                "description": "Minimum fan speed (%) to trigger fault check",
                "type": "float",
                "default": 50.0,
                "unit": "%",
                "min_value": 0.0,
                "max_value": 100.0,
            },
            "airflow_ratio_threshold": {
                "name": "Airflow Ratio Threshold",
                "description": "Minimum acceptable ratio of actual to expected airflow",
                "type": "float",
                "default": 0.75,
                "unit": "ratio",
                "min_value": 0.0,
                "max_value": 1.0,
            },
            "pressure_ratio_threshold": {
                "name": "Pressure Ratio Threshold",
                "description": "Minimum acceptable ratio of actual to expected static pressure",
                "type": "float",
                "default": 0.75,
                "unit": "ratio",
                "min_value": 0.0,
                "max_value": 1.0,
            },
            "design_airflow": {
                "name": "Design Airflow",
                "description": "Design airflow at 100% fan speed",
                "type": "float",
                "default": 10000.0,
                "unit": "CFM",
                "min_value": 0.0,
            },
            "design_pressure": {
                "name": "Design Static Pressure",
                "description": "Design static pressure at 100% fan speed",
                "type": "float",
                "default": 2.5,
                "unit": "in. w.g.",
                "min_value": 0.0,
            },
            "min_duration_minutes": {
                "name": "Minimum Duration",
                "description": "Minimum fault duration in minutes to report",
                "type": "float",
                "default": 15.0,
                "unit": "minutes",
                "min_value": 0.0,
            },
        },
        "instances": [
            {
                "fan_speed_command": "ahu_01/supply_fan_speed",
                "supply_airflow": "ahu_01/supply_airflow",
                "static_pressure": "ahu_01/static_pressure",
                "output_col": "ahu_01_fan_belt_slippage",
                "params": {
                    "design_airflow": 12000.0,
                    "design_pressure": 3.0,
                    "speed_threshold": 60.0,
                },
            }
        ],
    }
