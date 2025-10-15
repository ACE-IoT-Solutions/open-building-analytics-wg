"""AHU Outdoor Air Damper Stuck Open Detection.

Detects when the outdoor air damper fails to close to minimum position when
economizing is disabled. This causes excessive outdoor air to enter the AHU,
forcing mechanical heating or cooling.

Fault Symptoms:
- Mixed air temp pulled toward outdoor air temp
- Damper commanded to minimum but MAT indicates high OA fraction
- Excessive heating/cooling load during extreme weather

Criticality: HIGH
Economic Impact: $5,000-$15,000/year from conditioning excessive outdoor air
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect AHU outdoor air damper stuck open.

    Args:
        data_df: DataFrame with columns mapped via params:
            - oa_damper_cmd: OA damper position command (%)
            - mixed_air_temp: Mixed air temperature (°F)
            - return_air_temp: Return air temperature (°F)
            - outdoor_air_temp: Outdoor air temperature (°F)
            - supply_fan_status: Supply fan status (0=off, 1=on)

        params: Dictionary with thresholds:
            - min_damper_position: Expected minimum damper position (%, default: 20.0)
            - damper_cmd_threshold: Command below this indicates "closed" (%, default: 25.0)
            - temp_tolerance: Temperature tolerance for mixing calculation (°F, default: 3.0)
            - min_temp_difference: Minimum OAT-RAT difference for reliable detection (°F, default: 10.0)
            - persistence_threshold: Number of consecutive samples (default: 12)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    oa_damper_col = params.get("oa_damper_cmd_col", "oa_damper_cmd")
    mat_col = params.get("mixed_air_temp_col", "mixed_air_temp")
    rat_col = params.get("return_air_temp_col", "return_air_temp")
    oat_col = params.get("outdoor_air_temp_col", "outdoor_air_temp")
    fan_status_col = params.get("supply_fan_status_col", "supply_fan_status")

    # Get thresholds
    min_damper_pos = params.get("min_damper_position", 20.0)
    damper_cmd_thresh = params.get("damper_cmd_threshold", 25.0)
    temp_tol = params.get("temp_tolerance", 3.0)
    min_temp_diff = params.get("min_temp_difference", 10.0)
    persistence = params.get("persistence_threshold", 12)

    # Extract data
    oa_damper = data_df[oa_damper_col]
    mat = data_df[mat_col]
    rat = data_df[rat_col]
    oat = data_df[oat_col]
    fan_on = data_df[fan_status_col] > 0.5

    # Calculate expected MAT at minimum damper position
    # MAT_expected = RAT * (1 - min_damper_frac) + OAT * min_damper_frac
    min_damper_frac = min_damper_pos / 100.0
    expected_mat = rat * (1 - min_damper_frac) + oat * min_damper_frac

    # Damper commanded to minimum/closed
    damper_at_minimum = oa_damper < damper_cmd_thresh

    # Sufficient temperature difference for reliable detection
    sufficient_temp_diff = abs(oat - rat) > min_temp_diff

    # MAT is too close to OAT (indicates more than minimum OA)
    # If damper stuck open, MAT will be closer to OAT than expected
    mat_too_close_to_oat = abs(mat - oat) < abs(expected_mat - oat) - temp_tol

    # Fault condition
    fault_condition = (
        fan_on & damper_at_minimum & sufficient_temp_diff & mat_too_close_to_oat
    )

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
    Generate sample configuration for OA Damper Stuck Open detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "AHU Outdoor Air Damper Stuck Open",
        "description": "Detects when OA damper fails to close to minimum position, causing excessive outdoor air intake",
        "version": "1.0.0",
        "equipment_type": "AHU",
        "component": "Economizer Dampers",
        "criticality": "high",
        "required_inputs": [
            "oa_damper_cmd",
            "mixed_air_temp",
            "return_air_temp",
            "outdoor_air_temp",
            "supply_fan_status",
        ],
        "params": {
            "min_damper_position": {
                "name": "Minimum Damper Position",
                "description": "Expected minimum OA damper position for ventilation",
                "type": "float",
                "default": 20.0,
                "unit": "percent",
                "min": 0.0,
                "max": 50.0,
            },
            "damper_cmd_threshold": {
                "name": "Damper Command Threshold",
                "description": "Commands below this indicate damper should be at minimum",
                "type": "float",
                "default": 25.0,
                "unit": "percent",
                "min": 0.0,
                "max": 50.0,
            },
            "temp_tolerance": {
                "name": "Temperature Tolerance",
                "description": "Tolerance for mixing calculations",
                "type": "float",
                "default": 3.0,
                "unit": "degF",
                "min": 0.5,
                "max": 10.0,
            },
            "min_temp_difference": {
                "name": "Minimum Temperature Difference",
                "description": "Minimum OAT-RAT difference for reliable fault detection",
                "type": "float",
                "default": 10.0,
                "unit": "degF",
                "min": 5.0,
                "max": 30.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive samples fault must persist",
                "type": "int",
                "default": 12,
                "unit": "samples",
                "min": 1,
                "max": 50,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:AHU",
            "required_points": {
                "oa_damper_cmd": "brick:Outside_Damper_Command",
                "mixed_air_temp": "brick:Mixed_Air_Temperature_Sensor",
                "return_air_temp": "brick:Return_Air_Temperature_Sensor",
                "outdoor_air_temp": "brick:Outside_Air_Temperature_Sensor",
                "supply_fan_status": "brick:Supply_Fan_Status",
            },
            "relationships": ["brick:AHU brick:hasPart brick:Damper"],
        },
        "fault_metadata": {
            "fault_code": "AHU_OA_DAMPER_STUCK_OPEN",
            "category": "mechanical_component",
            "can_suppress": [],
            "masked_by": [
                "SENSOR_MAT_BIAS"
            ],  # MAT sensor bias can cause false positive
            "causes": [
                "EXCESSIVE_HEATING_LOAD",
                "EXCESSIVE_COOLING_LOAD",
            ],
            "estimated_energy_impact": "5000-15000 USD/year",
            "comfort_impact": "moderate - zones may struggle to maintain setpoint",
        },
    }
