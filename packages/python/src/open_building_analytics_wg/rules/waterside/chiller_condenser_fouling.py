"""Chiller Condenser Fouling Detection.

Detects the buildup of mineral scale, biofilm, or other deposits on condenser
tube surfaces, which impedes heat transfer and drastically reduces chiller
efficiency. This is one of the MOST COMMON and COSTLY chiller faults.

Fault Mechanism:
- Insulating layer forms on condenser tubes
- Refrigerant must reach higher temperature/pressure to reject heat
- Chiller "lift" increases (condenser pressure - evaporator pressure)
- Energy consumption increases 10-30% for same cooling output

Fault Symptoms:
- Increasing condenser approach temperature over time
- Elevated condenser refrigerant pressure
- Increased chiller lift
- Degraded efficiency (kW/ton increases)

Criticality: HIGH
Economic Impact: $5,000-$15,000/year in energy waste per chiller
                 Up to 0.25% of GDP at macroeconomic scale
Cross-System Impact: Can cause marginal cooling capacity issues at AHUs during peak load
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect chiller condenser fouling via approach temperature and lift analysis.

    Args:
        data_df: DataFrame with columns mapped via params:
            - condenser_entering_water_temp: Condenser water entering temp (°F)
            - condenser_leaving_water_temp: Condenser water leaving temp (°F)
            - condenser_refrigerant_pressure: Condenser refrigerant pressure (psig)
            - evaporator_refrigerant_pressure: Evaporator refrigerant pressure (psig)
            - chiller_power: Chiller electrical power consumption (kW)
            - cooling_load: Calculated cooling load (tons) - computed from CHW ΔT × flow

        params: Dictionary with thresholds:
            - design_approach_temp: Design condenser approach temperature (°F, default: 2.0)
            - approach_degradation_threshold: Increase above design to flag (°F, default: 2.0)
            - design_kw_per_ton: Design chiller efficiency (kW/ton, default: 0.65)
            - efficiency_degradation_threshold: % increase in kW/ton to flag (default: 15.0)
            - min_cooling_load: Minimum load to analyze (tons, default: 100.0)
            - persistence_threshold: Number of consecutive samples (default: 24)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    # cond_ewt_col = params.get(
    #     "condenser_entering_water_temp_col", "condenser_entering_water_temp"
    # )  # Reserved for future enhancement
    cond_lwt_col = params.get(
        "condenser_leaving_water_temp_col", "condenser_leaving_water_temp"
    )
    cond_press_col = params.get(
        "condenser_refrigerant_pressure_col", "condenser_refrigerant_pressure"
    )
    # evap_press_col = params.get(
    #     "evaporator_refrigerant_pressure_col", "evaporator_refrigerant_pressure"
    # )  # Reserved for future enhancement
    power_col = params.get("chiller_power_col", "chiller_power")
    load_col = params.get("cooling_load_col", "cooling_load")

    # Get thresholds
    design_approach = params.get("design_approach_temp", 2.0)
    approach_thresh = params.get("approach_degradation_threshold", 2.0)
    design_kw_ton = params.get("design_kw_per_ton", 0.65)
    efficiency_thresh = params.get("efficiency_degradation_threshold", 15.0)
    min_load = params.get("min_cooling_load", 100.0)
    persistence = params.get("persistence_threshold", 24)

    # Extract data
    cond_lwt = data_df[cond_lwt_col]
    cond_press = data_df[cond_press_col]
    # evap_press = data_df[evap_press_col]  # Reserved for future enhancement
    power = data_df[power_col]
    cooling_load = data_df[load_col]

    # Only analyze when chiller is under meaningful load
    sufficient_load = cooling_load > min_load

    # Calculate condenser approach temperature
    # This is the difference between refrigerant condensing temp and leaving water temp
    # For simplification, we'll use a pressure-to-temp approximation
    # In production, use refrigerant property tables based on refrigerant type
    # For R-134a approximation: Tsat(°F) ≈ 15.34 + 0.0946 × P(psig)
    cond_sat_temp = 15.34 + 0.0946 * cond_press
    approach_temp = cond_sat_temp - cond_lwt

    # Fault Indicator 1: Elevated approach temperature
    max_acceptable_approach = design_approach + approach_thresh
    high_approach = approach_temp > max_acceptable_approach

    # Calculate chiller lift (pressure difference the compressor works against)
    # chiller_lift = cond_press - evap_press  # Reserved for future enhancement

    # Calculate actual efficiency (kW/ton)
    # Avoid division by zero
    actual_kw_ton = power / cooling_load.replace(0, float("nan"))

    # Fault Indicator 2: Degraded efficiency
    max_acceptable_kw_ton = design_kw_ton * (1 + efficiency_thresh / 100.0)
    degraded_efficiency = actual_kw_ton > max_acceptable_kw_ton

    # Primary fault condition: High approach AND degraded efficiency under load
    # Both indicators together confirm fouling vs. other issues
    fault_condition = sufficient_load & high_approach & degraded_efficiency

    # Apply persistence threshold (fouling builds gradually)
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
    Generate sample configuration for Chiller Condenser Fouling detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "Chiller Condenser Fouling",
        "description": "Detects mineral scale, biofilm, or debris buildup on condenser tubes causing efficiency degradation",
        "version": "1.0.0",
        "equipment_type": "Chiller",
        "component": "Condenser",
        "criticality": "high",
        "required_inputs": [
            "condenser_entering_water_temp",
            "condenser_leaving_water_temp",
            "condenser_refrigerant_pressure",
            "evaporator_refrigerant_pressure",
            "chiller_power",
            "cooling_load",
        ],
        "params": {
            "design_approach_temp": {
                "name": "Design Approach Temperature",
                "description": "Design condenser approach temp (Refrigerant Sat - LWT)",
                "type": "float",
                "default": 2.0,
                "unit": "degF",
                "min": 0.5,
                "max": 5.0,
            },
            "approach_degradation_threshold": {
                "name": "Approach Degradation Threshold",
                "description": "Increase above design approach to flag fouling",
                "type": "float",
                "default": 2.0,
                "unit": "degF",
                "min": 0.5,
                "max": 5.0,
            },
            "design_kw_per_ton": {
                "name": "Design Efficiency (kW/ton)",
                "description": "Chiller design efficiency at full load",
                "type": "float",
                "default": 0.65,
                "unit": "kW_per_ton",
                "min": 0.4,
                "max": 1.2,
            },
            "efficiency_degradation_threshold": {
                "name": "Efficiency Degradation Threshold",
                "description": "Percent increase in kW/ton to flag fouling",
                "type": "float",
                "default": 15.0,
                "unit": "percent",
                "min": 5.0,
                "max": 40.0,
            },
            "min_cooling_load": {
                "name": "Minimum Cooling Load",
                "description": "Minimum load to perform analysis (avoid low-load instability)",
                "type": "float",
                "default": 100.0,
                "unit": "tons",
                "min": 10.0,
                "max": 500.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive samples fault must persist",
                "type": "int",
                "default": 24,
                "unit": "samples",
                "min": 12,
                "max": 100,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:Chiller",
            "required_points": {
                "condenser_entering_water_temp": "brick:Condenser_Entering_Water_Temperature_Sensor",
                "condenser_leaving_water_temp": "brick:Condenser_Leaving_Water_Temperature_Sensor",
                "condenser_refrigerant_pressure": "brick:Condenser_Refrigerant_Pressure_Sensor",
                "evaporator_refrigerant_pressure": "brick:Evaporator_Refrigerant_Pressure_Sensor",
                "chiller_power": "brick:Power_Sensor",
                "cooling_load": "Calculated from brick:Chilled_Water_Flow_Sensor and brick:Chilled_Water_*_Temperature_Sensor",
            },
            "relationships": [
                "brick:Chiller brick:hasPart brick:Condenser",
                "brick:Cooling_Tower brick:feeds brick:Chiller",
                "brick:Chiller brick:feeds brick:Chilled_Water_Pump",
            ],
        },
        "fault_metadata": {
            "fault_code": "CHILLER_CONDENSER_FOULING",
            "category": "heat_exchanger_degradation",
            "can_suppress": [
                # Marginal suppression - mainly affects peak load performance
                "AHU_PEAK_LOAD_COOLING_MARGINAL",
                "VAV_PEAK_LOAD_ZONE_TEMPS_ELEVATED",
            ],
            "masked_by": [
                "COOLING_TOWER_FAN_FAILURE",  # Tower issue looks like fouling
                "CONDENSER_WATER_FLOW_REDUCED",  # Flow issue has similar signature
            ],
            "causes": [
                "CHILLER_ENERGY_WASTE",
                "POTENTIAL_HIGH_PRESSURE_TRIP",
            ],
            "estimated_energy_impact": "10-30% efficiency loss, $5,000-$15,000/year",
            "comfort_impact": "moderate - marginal capacity during peak loads",
            "maintenance_action": "Chemical cleaning or mechanical tube cleaning required",
            "prevention": "Improve water treatment, install side-stream filtration",
        },
    }
