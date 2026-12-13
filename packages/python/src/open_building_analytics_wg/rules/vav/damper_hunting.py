"""VAV Damper Hunting/Unstable Control Detection.

Detects when the VAV damper actuator continuously oscillates, unable to settle
at the airflow setpoint. This is typically caused by poor PID tuning, mechanical
binding, or control loop conflicts.

Fault Symptoms:
- Rapidly fluctuating airflow readings
- Rapidly fluctuating damper position
- Audible noise in occupied space
- Occupant complaints about air movement

Criticality: MEDIUM
Economic Impact: Premature actuator wear, occupant discomfort
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect VAV damper hunting/unstable control.

    Args:
        data_df: DataFrame with columns mapped via params:
            - vav_airflow: VAV airflow sensor (CFM)
            - vav_airflow_setpoint: VAV airflow setpoint (CFM)
            - damper_position: Damper position command (%)

        params: Dictionary with thresholds:
            - airflow_std_threshold: Std dev threshold for airflow oscillation (CFM, default: 50.0)
            - damper_std_threshold: Std dev threshold for damper oscillation (%, default: 10.0)
            - rolling_window: Window for std dev calculation (samples, default: 12)
            - min_active_airflow: Minimum airflow to analyze (CFM, default: 100.0)
            - persistence_threshold: Number of consecutive samples (default: 6)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    airflow_col = params.get("vav_airflow_col", "vav_airflow")
    setpoint_col = params.get("vav_airflow_setpoint_col", "vav_airflow_setpoint")
    damper_col = params.get("damper_position_col", "damper_position")

    # Get thresholds
    airflow_std_thresh = params.get("airflow_std_threshold", 50.0)
    damper_std_thresh = params.get("damper_std_threshold", 10.0)
    rolling_window = params.get("rolling_window", 12)
    min_airflow = params.get("min_active_airflow", 100.0)
    persistence = params.get("persistence_threshold", 6)

    # Extract data
    airflow = data_df[airflow_col]
    setpoint = data_df[setpoint_col]
    damper = data_df[damper_col]

    # Only analyze when VAV is actively controlling
    vav_active = (airflow > min_airflow) | (setpoint > min_airflow)

    # Calculate rolling standard deviation of airflow
    airflow_std = airflow.rolling(
        window=rolling_window, min_periods=rolling_window
    ).std()

    # Calculate rolling standard deviation of damper position
    damper_std = damper.rolling(window=rolling_window, min_periods=rolling_window).std()

    # High variation indicates hunting/oscillation
    high_airflow_variation = airflow_std > airflow_std_thresh
    high_damper_variation = damper_std > damper_std_thresh

    # Fault condition: Both airflow and damper oscillating while VAV active
    fault_condition = vav_active & high_airflow_variation & high_damper_variation

    # Apply persistence threshold
    fault_persistent = (
        fault_condition.rolling(window=persistence, min_periods=persistence)
        .sum()
        .fillna(0)
        >= persistence
    )

    data_df[output_col] = fault_persistent.astype(int)

    return data_df


def generate_sample_config() -> dict:
    """
    Generate sample configuration for Damper Hunting detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "VAV Damper Hunting/Unstable Control",
        "description": "Detects when VAV damper oscillates continuously, unable to settle at setpoint",
        "version": "1.0.0",
        "equipment_type": "VAV",
        "component": "Damper Actuator / Control Loop",
        "criticality": "medium",
        "required_inputs": [
            "vav_airflow",
            "vav_airflow_setpoint",
            "damper_position",
        ],
        "params": {
            "airflow_std_threshold": {
                "name": "Airflow Std Dev Threshold",
                "description": "Standard deviation threshold for airflow oscillation",
                "type": "float",
                "default": 50.0,
                "unit": "CFM",
                "min": 10.0,
                "max": 200.0,
            },
            "damper_std_threshold": {
                "name": "Damper Std Dev Threshold",
                "description": "Standard deviation threshold for damper position oscillation",
                "type": "float",
                "default": 10.0,
                "unit": "percent",
                "min": 2.0,
                "max": 30.0,
            },
            "rolling_window": {
                "name": "Rolling Window",
                "description": "Number of samples for rolling std dev calculation",
                "type": "int",
                "default": 12,
                "unit": "samples",
                "min": 6,
                "max": 30,
            },
            "min_active_airflow": {
                "name": "Minimum Active Airflow",
                "description": "Minimum airflow to consider VAV active",
                "type": "float",
                "default": 100.0,
                "unit": "CFM",
                "min": 0.0,
                "max": 500.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive samples fault must persist",
                "type": "int",
                "default": 6,
                "unit": "samples",
                "min": 3,
                "max": 20,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:VAV",
            "required_points": {
                "vav_airflow": "brick:Air_Flow_Sensor",
                "vav_airflow_setpoint": "brick:Air_Flow_Setpoint",
                "damper_position": "brick:Damper_Position_Command",
            },
            "relationships": ["brick:VAV brick:hasPart brick:Damper"],
        },
        "fault_metadata": {
            "fault_code": "VAV_DAMPER_HUNTING",
            "category": "control_system",
            "can_suppress": [],
            "masked_by": [
                "VAV_FAILED_AIRFLOW_SENSOR"
            ],  # Sensor failure can look like hunting
            "causes": ["OCCUPANT_DISCOMFORT", "ACTUATOR_WEAR"],
            "estimated_energy_impact": "negligible",
            "comfort_impact": "moderate - occupant complaints about noise/drafts",
            "maintenance_action": "Re-tune PID controller or replace actuator",
        },
    }
