"""AHU Supply Fan Motor Failure Detection.

Detects when the supply fan motor fails due to electrical issues, burnout, or
capacitor failure. This is a CRITICAL fault requiring immediate attention as it
results in complete loss of ventilation and conditioning.

Fault Symptoms:
- Fan status OFF despite command ON
- Zero airflow despite fan enabled
- No VFD response to commands

Criticality: CRITICAL
Economic Impact: Complete loss of ventilation to all served zones
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect AHU supply fan motor failure.

    Args:
        data_df: DataFrame with columns mapped via params:
            - fan_command: Supply fan enable command (0=off, 1=on)
            - fan_status: Supply fan actual status (0=off, 1=on)
            - supply_airflow: Supply airflow sensor reading (CFM)
            - Optional: vfd_speed_cmd: VFD speed command (%)

        params: Dictionary with thresholds:
            - min_airflow_threshold: Minimum airflow when fan should be on (CFM, default: 100.0)
            - persistence_threshold: Number of consecutive samples (default: 3)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings with defaults
    fan_cmd_col = params.get("fan_command_col", "fan_command")
    fan_status_col = params.get("fan_status_col", "fan_status")
    airflow_col = params.get("supply_airflow_col", "supply_airflow")

    # Get thresholds
    min_airflow = params.get("min_airflow_threshold", 100.0)
    persistence = params.get("persistence_threshold", 3)

    # Extract data
    fan_cmd = data_df[fan_cmd_col]
    fan_status = data_df[fan_status_col]
    airflow = data_df[airflow_col]

    # Fault condition: Fan commanded ON but status OFF and no airflow
    fan_commanded_on = fan_cmd > 0.5  # Binary: 0 or 1
    fan_status_off = fan_status < 0.5  # Binary: 0 or 1
    no_airflow = airflow < min_airflow

    # All three conditions must be true
    fault_condition = fan_commanded_on & fan_status_off & no_airflow

    # Apply persistence threshold using rolling window
    fault_persistent = (
        fault_condition.rolling(window=persistence, min_periods=persistence)
        .sum()
        .fillna(0)
        >= persistence
    )

    # Output as integer (0 or 1)
    data_df[output_col] = fault_persistent.astype(int)

    return data_df


def generate_sample_config() -> dict:
    """
    Generate sample configuration for AHU Fan Motor Failure detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "AHU Supply Fan Motor Failure",
        "description": "Detects when supply fan motor fails completely - fan commanded ON but status OFF and zero airflow",
        "version": "1.0.0",
        "equipment_type": "AHU",
        "component": "Supply Fan Motor",
        "criticality": "critical",
        "required_inputs": [
            "fan_command",
            "fan_status",
            "supply_airflow",
        ],
        "params": {
            "min_airflow_threshold": {
                "name": "Minimum Airflow Threshold",
                "description": "Minimum airflow expected when fan is commanded on",
                "type": "float",
                "default": 100.0,
                "unit": "CFM",
                "min": 0.0,
                "max": 10000.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive samples fault must persist",
                "type": "int",
                "default": 3,
                "unit": "samples",
                "min": 1,
                "max": 20,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:AHU",
            "required_points": {
                "fan_command": "brick:Supply_Fan_Command",
                "fan_status": "brick:Supply_Fan_Status",
                "supply_airflow": "brick:Supply_Air_Flow_Sensor",
            },
            "relationships": ["brick:AHU brick:hasPart brick:Supply_Fan"],
        },
        "fault_metadata": {
            "fault_code": "AHU_FAN_MOTOR_FAILURE",
            "category": "mechanical_component",
            "can_suppress": [
                "ALL_DOWNSTREAM_VAV_FAULTS"
            ],  # Fan failure suppresses ALL VAV issues
            "masked_by": [],  # Critical fault, unlikely to be masked
            "causes": [
                "VAV_AIRFLOW_NOT_MET",
                "VAV_STARVATION",
                "ZONE_TEMP_NOT_MET",
            ],  # Causes all downstream issues
            "estimated_energy_impact": "0 USD/year (no operation)",
            "comfort_impact": "critical - complete loss of conditioning",
            "safety_impact": "high - loss of ventilation",
        },
    }
