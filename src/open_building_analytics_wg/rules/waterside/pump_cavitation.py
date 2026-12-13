"""Pump Cavitation Detection.

Detects the formation and collapse of vapor bubbles at the pump inlet due to
insufficient Net Positive Suction Head (NPSH). This is one of the most
DESTRUCTIVE pump faults, capable of destroying an impeller in days/weeks.

Fault Mechanism:
- Pressure at pump inlet drops below vapor pressure of water
- Water flashes to vapor, forming bubbles
- Bubbles collapse violently against impeller, creating shockwaves
- Shockwaves erode impeller material (cavitation pitting)

Fault Symptoms:
- Loud gravel-like or popcorn-popping noise
- High frequency vibration (characteristic signature)
- Fluctuating discharge pressure
- Fluctuating flow rate
- Reduced pump efficiency

Criticality: HIGH
Economic Impact: Equipment damage (impeller replacement $10K-$50K)
                 Unplanned downtime ($50K+ for critical systems)
                 Creates unstable flow → downstream control issues
Cross-System Impact: Flow instability creates AHU coil valve hunting, zone temp instability
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect pump cavitation via vibration analysis and flow/pressure instability.

    Args:
        data_df: DataFrame with columns mapped via params:
            - vibration: Pump vibration sensor (acceleration in g or velocity in in/sec)
            - discharge_pressure: Pump discharge pressure (psig)
            - flow_rate: Pump flow rate (GPM)
            - Optional: suction_pressure: Pump suction pressure (psig)
            - Optional: water_temp: Water temperature at pump inlet (°F)

        params: Dictionary with thresholds:
            - vibration_threshold: Vibration level indicating cavitation (default: 0.3)
            - vibration_unit: Unit of vibration sensor ('g' or 'in_per_sec', default: 'in_per_sec')
            - pressure_std_threshold: Std dev of discharge pressure indicating instability (psi, default: 2.0)
            - flow_std_threshold: Std dev of flow rate indicating instability (GPM, default: 50.0)
            - rolling_window: Window for std dev calculation (samples, default: 12)
            - persistence_threshold: Number of consecutive samples (default: 6)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    vibration_col = params.get("vibration_col", "vibration")
    discharge_press_col = params.get("discharge_pressure_col", "discharge_pressure")
    flow_col = params.get("flow_rate_col", "flow_rate")
    suction_press_col = params.get("suction_pressure_col", None)
    water_temp_col = params.get("water_temp_col", None)

    # Get thresholds
    vib_threshold = params.get("vibration_threshold", 0.3)
    # vib_unit = params.get("vibration_unit", "in_per_sec")  # Reserved for future enhancement
    pressure_std_thresh = params.get("pressure_std_threshold", 2.0)
    flow_std_thresh = params.get("flow_std_threshold", 50.0)
    rolling_window = params.get("rolling_window", 12)
    persistence = params.get("persistence_threshold", 6)

    # Extract data
    vibration = data_df[vibration_col]
    discharge_pressure = data_df[discharge_press_col]
    flow_rate = data_df[flow_col]

    # Fault Indicator 1: High vibration (PRIMARY indicator)
    # Cavitation creates characteristic high-frequency vibration
    high_vibration = vibration > vib_threshold

    # Fault Indicator 2: Unstable discharge pressure
    # Calculate rolling standard deviation of discharge pressure
    pressure_std = discharge_pressure.rolling(
        window=rolling_window, min_periods=rolling_window
    ).std()
    unstable_pressure = pressure_std > pressure_std_thresh

    # Fault Indicator 3: Unstable flow rate
    # Calculate rolling standard deviation of flow
    flow_std = flow_rate.rolling(
        window=rolling_window, min_periods=rolling_window
    ).std()
    unstable_flow = flow_std > flow_std_thresh

    # Fault Indicator 4 (Optional): NPSH check if suction pressure available
    # NPSH Available = (Suction Pressure + Atmospheric Pressure) - Vapor Pressure
    # This is simplified - production should use proper NPSH calculation
    low_npsh = pd.Series(False, index=data_df.index)
    if suction_press_col and water_temp_col:
        if suction_press_col in data_df.columns and water_temp_col in data_df.columns:
            suction_pressure = data_df[suction_press_col]
            water_temp = data_df[water_temp_col]

            # Simplified vapor pressure calculation (approximate for water)
            # Actual production should use steam tables
            # For T in °F, rough approximation of vapor pressure in psig
            vapor_pressure = 0.0007 * (water_temp**2.3) - 14.7  # Rough approximation

            # NPSH available (simplified)
            npsh_available = suction_pressure + 14.7 - vapor_pressure

            # If NPSH < 10 ft (very rough threshold), flag
            low_npsh = npsh_available < 4.3  # 10 ft of water ≈ 4.3 psi

    # Primary fault condition: High vibration AND (unstable pressure OR unstable flow)
    # The combination distinguishes cavitation from other vibration sources
    fault_condition = high_vibration & (unstable_pressure | unstable_flow)

    # Enhanced detection if NPSH data available
    if low_npsh.any():
        fault_condition = fault_condition | (low_npsh & high_vibration)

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
    Generate sample configuration for Pump Cavitation detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "Pump Cavitation",
        "description": "Detects vapor bubble formation and collapse at pump inlet causing impeller erosion and failure",
        "version": "1.0.0",
        "equipment_type": "Pump",
        "component": "Impeller",
        "criticality": "high",
        "required_inputs": [
            "vibration",
            "discharge_pressure",
            "flow_rate",
        ],
        "optional_inputs": [
            "suction_pressure",
            "water_temp",
            "acoustic_sensor",
        ],
        "params": {
            "vibration_threshold": {
                "name": "Vibration Threshold",
                "description": "Vibration level indicating cavitation",
                "type": "float",
                "default": 0.3,
                "unit": "in_per_sec or g",
                "min": 0.1,
                "max": 2.0,
            },
            "vibration_unit": {
                "name": "Vibration Unit",
                "description": "Unit of vibration measurement",
                "type": "string",
                "default": "in_per_sec",
                "options": ["in_per_sec", "g"],
            },
            "pressure_std_threshold": {
                "name": "Pressure Std Dev Threshold",
                "description": "Std dev of discharge pressure indicating instability",
                "type": "float",
                "default": 2.0,
                "unit": "psig",
                "min": 0.5,
                "max": 10.0,
            },
            "flow_std_threshold": {
                "name": "Flow Std Dev Threshold",
                "description": "Std dev of flow rate indicating instability",
                "type": "float",
                "default": 50.0,
                "unit": "GPM",
                "min": 10.0,
                "max": 500.0,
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
            "equipment_class": "brick:Pump (brick:Chilled_Water_Pump, brick:Condenser_Water_Pump, etc.)",
            "required_points": {
                "vibration": "brick:Vibration_Sensor",
                "discharge_pressure": "brick:Discharge_Water_Pressure_Sensor",
                "flow_rate": "brick:Water_Flow_Sensor",
            },
            "optional_points": {
                "suction_pressure": "brick:Suction_Water_Pressure_Sensor",
                "water_temp": "brick:Entering_Water_Temperature_Sensor",
            },
            "relationships": [
                "brick:Pump brick:hasPart brick:Impeller",
                "brick:Pump brick:feeds ?downstream_equipment",
            ],
        },
        "fault_metadata": {
            "fault_code": "PUMP_CAVITATION",
            "category": "mechanical_damage",
            "can_suppress": [
                # Flow instability creates control issues downstream
                "AHU_COIL_VALVE_HUNTING",
                "AHU_SAT_UNSTABLE",
                "VAV_REHEAT_VALVE_HUNTING",
                "VAV_ZONE_TEMP_OSCILLATIONS",
            ],
            "masked_by": [],  # Cavitation is distinctive, hard to mask
            "causes": [
                "IMPELLER_EROSION",
                "BEARING_FAILURE",
                "SEAL_FAILURE",
                "DOWNSTREAM_FLOW_INSTABILITY",
                "CONTROL_INSTABILITY_CASCADE",
            ],
            "estimated_energy_impact": "Moderate - reduced pump efficiency",
            "comfort_impact": "moderate - flow instability affects temperature control",
            "equipment_damage_risk": "CRITICAL - can destroy impeller in days/weeks",
            "economic_impact": "Impeller replacement: $10K-$50K, Downtime: $50K+",
            "maintenance_action": "IMMEDIATE - Inspect pump suction conditions, verify NPSH, check strainers, adjust system",
            "prevention": "Ensure adequate NPSH, proper pump sizing, strainer maintenance",
        },
    }
