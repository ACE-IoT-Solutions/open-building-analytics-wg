"""Cooling Tower Fan Failure/Degradation Detection.

Detects mechanical or electrical failure of the cooling tower fan motor, or
degradation of fan performance (blade damage, belt slippage, VFD issues).

This is one of the HIGHEST IMPACT water-side faults for alarm suppression:
- Single fan failure can create 200+ downstream air-side alarms
- Causes chiller inefficiency, building-wide cooling issues
- Critical for demonstrating cross-system fault hierarchy

Fault Symptoms:
- Fan motor current draw below expected
- Fan speed below command (if VFD equipped)
- High vibration (if sensors available)
- Cooling tower leaving water temperature elevated
- High approach temperature (LWT - Wet Bulb Temp)

Criticality: HIGH
Economic Impact: High chiller energy waste, potential building shutdown
Cross-System Impact: Suppresses 200+ downstream chiller/AHU/VAV alarms
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect cooling tower fan failure or degradation.

    Args:
        data_df: DataFrame with columns mapped via params:
            - fan_power_or_current: Fan motor power (kW) or current draw (amps)
            - leaving_water_temp: Cooling tower leaving water temperature (°F)
            - wet_bulb_temp: Outdoor wet bulb temperature (°F)
            - Optional: fan_speed: Fan actual speed (RPM) if VFD equipped
            - Optional: fan_speed_cmd: Fan speed command (RPM or %)

        params: Dictionary with thresholds:
            - expected_fan_current: Expected fan current at full speed (amps, default: 18.0)
            - current_deviation_threshold: % below expected to flag (default: 25.0)
            - design_approach_temp: Design approach temperature (°F, default: 10.0)
            - approach_temp_threshold: Approach temp above design to flag (°F, default: 5.0)
            - persistence_threshold: Number of consecutive samples (default: 12)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    fan_power_col = params.get("fan_power_or_current_col", "fan_power_or_current")
    lwt_col = params.get("leaving_water_temp_col", "leaving_water_temp")
    wbt_col = params.get("wet_bulb_temp_col", "wet_bulb_temp")
    fan_speed_col = params.get("fan_speed_col", None)
    fan_speed_cmd_col = params.get("fan_speed_cmd_col", None)

    # Get thresholds
    expected_current = params.get("expected_fan_current", 18.0)
    current_dev_thresh = params.get("current_deviation_threshold", 25.0)
    design_approach = params.get("design_approach_temp", 10.0)
    approach_thresh = params.get("approach_temp_threshold", 5.0)
    persistence = params.get("persistence_threshold", 12)

    # Extract data
    fan_power = data_df[fan_power_col]
    lwt = data_df[lwt_col]
    wbt = data_df[wbt_col]

    # Calculate approach temperature (key performance indicator)
    approach_temp = lwt - wbt

    # Fault Indicator 1: Low fan power/current (motor degradation)
    current_threshold = expected_current * (1 - current_dev_thresh / 100.0)
    low_fan_current = fan_power < current_threshold

    # Fault Indicator 2: High approach temperature (poor heat rejection)
    max_acceptable_approach = design_approach + approach_thresh
    high_approach = approach_temp > max_acceptable_approach

    # Fault Indicator 3 (Optional): Speed below command if VFD equipped
    speed_mismatch = pd.Series(False, index=data_df.index)
    if fan_speed_col and fan_speed_cmd_col:
        if fan_speed_col in data_df.columns and fan_speed_cmd_col in data_df.columns:
            fan_speed = data_df[fan_speed_col]
            fan_speed_cmd = data_df[fan_speed_cmd_col]
            # Speed should be within 10% of command
            speed_mismatch = (fan_speed < fan_speed_cmd * 0.9) & (fan_speed_cmd > 10)

    # Primary fault condition: Low current AND high approach
    # This confirms fan degradation is actually affecting performance
    fault_condition = low_fan_current & high_approach

    # Enhanced detection if speed data available
    if speed_mismatch.any():
        fault_condition = fault_condition | (speed_mismatch & high_approach)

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
    Generate sample configuration for Cooling Tower Fan Failure detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "Cooling Tower Fan Failure/Degradation",
        "description": "Detects cooling tower fan motor failure or performance degradation (belt slippage, blade damage, VFD issues)",
        "version": "1.0.0",
        "equipment_type": "Cooling_Tower",
        "component": "Fan_Motor",
        "criticality": "high",
        "required_inputs": [
            "fan_power_or_current",
            "leaving_water_temp",
            "wet_bulb_temp",
        ],
        "optional_inputs": ["fan_speed", "fan_speed_cmd", "vibration"],
        "params": {
            "expected_fan_current": {
                "name": "Expected Fan Current",
                "description": "Expected fan motor current draw at full speed from nameplate",
                "type": "float",
                "default": 18.0,
                "unit": "amps",
                "min": 1.0,
                "max": 200.0,
            },
            "current_deviation_threshold": {
                "name": "Current Deviation Threshold",
                "description": "Percent below expected current to flag as fault",
                "type": "float",
                "default": 25.0,
                "unit": "percent",
                "min": 10.0,
                "max": 50.0,
            },
            "design_approach_temp": {
                "name": "Design Approach Temperature",
                "description": "Design cooling tower approach temp (LWT - WBT)",
                "type": "float",
                "default": 10.0,
                "unit": "degF",
                "min": 5.0,
                "max": 20.0,
            },
            "approach_temp_threshold": {
                "name": "Approach Temperature Threshold",
                "description": "Degrees above design approach to flag as fault",
                "type": "float",
                "default": 5.0,
                "unit": "degF",
                "min": 2.0,
                "max": 15.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive samples fault must persist",
                "type": "int",
                "default": 12,
                "unit": "samples",
                "min": 6,
                "max": 50,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:Cooling_Tower",
            "required_points": {
                "fan_power_or_current": "brick:Power_Sensor or brick:Current_Sensor",
                "leaving_water_temp": "brick:Leaving_Water_Temperature_Sensor",
                "wet_bulb_temp": "brick:Wet_Bulb_Temperature_Sensor",
            },
            "optional_points": {
                "fan_speed": "brick:Speed_Sensor",
                "fan_speed_cmd": "brick:Speed_Setpoint or brick:Speed_Command",
                "vibration": "brick:Vibration_Sensor",
            },
            "relationships": [
                "brick:Cooling_Tower brick:hasPart brick:Fan",
                "brick:Cooling_Tower brick:feeds brick:Chiller",
            ],
        },
        "fault_metadata": {
            "fault_code": "COOLING_TOWER_FAN_FAILURE",
            "category": "mechanical_component",
            "can_suppress": [
                # Direct thermal chain - HIGH impact suppression
                "CHILLER_HIGH_CONDENSER_PRESSURE",
                "CHILLER_HIGH_LIFT",
                "CHILLER_LOW_EFFICIENCY",
                "CHILLER_HIGH_APPROACH_TEMP",
                "CHW_SUPPLY_TEMP_HIGH",
                # All downstream air-side (discovered via Brick relationships)
                "AHU_COOLING_COIL_UNABLE_TO_MEET",
                "AHU_SAT_ABOVE_SETPOINT",
                "VAV_ZONE_TEMP_NOT_MET",
                # System-level aggregates
                "BUILDING_COOLING_CAPACITY_REDUCED",
            ],
            "masked_by": [],  # Root cause fault, not masked
            "causes": [
                "CHILLER_EFFICIENCY_DEGRADATION",
                "BUILDING_WIDE_COOLING_ISSUES",
            ],
            "estimated_energy_impact": "Chiller: +15-30% energy, $5,000-$15,000/year",
            "comfort_impact": "critical - potential building-wide cooling failure",
            "suppression_benefit": "Prevents 200+ downstream air-side alarms",
            "thermal_dependency_chain": [
                "Cooling_Tower",
                "Chiller",
                "CHW_Pump",
                "AHU_Cooling_Coil",
                "VAV",
            ],
        },
    }
