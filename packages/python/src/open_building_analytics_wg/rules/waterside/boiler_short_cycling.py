"""Boiler Short Cycling Detection.

Detects when a boiler fires for very short durations, shuts off, and restarts
in rapid succession. This is one of the MOST WASTEFUL operational faults,
causing 15-50% efficiency loss and extreme mechanical wear.

Fault Mechanism:
- Boiler oversized for actual heating load
- Low system flow rate
- Improper control settings (differential too narrow)
- Boiler rapidly satisfies thermostat, shuts down, then load quickly reappears

Fault Symptoms:
- High cycling frequency (>6 cycles per hour)
- Short run times (<8-10 minutes per cycle)
- Hot water temperature instability
- Excessive pre-purge and post-purge losses

Criticality: HIGH
Economic Impact: $50,000-$123,000/year in fuel waste (per DOE case study)
                 15-50% efficiency loss
                 Accelerated component wear (igniter, gas valve, fan)
Cross-System Impact: HW temperature instability → AHU heating coil control issues →
                     VAV reheat valve hunting → zone temperature fluctuations
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect boiler short cycling via ON/OFF status analysis.

    Args:
        data_df: DataFrame with columns mapped via params:
            - boiler_status: Boiler ON/OFF status (1=on, 0=off)
            - hw_supply_temp: Hot water supply temperature (°F)
            - Optional: hw_return_temp: Hot water return temperature (°F)

        params: Dictionary with thresholds:
            - max_cycles_per_hour: Maximum acceptable cycles per hour (default: 6)
            - min_run_time_minutes: Minimum acceptable run time (minutes, default: 8.0)
            - evaluation_window_hours: Rolling window for cycle counting (hours, default: 1.0)
            - sample_interval_minutes: Time between samples (minutes, default: 5.0)
            - persistence_threshold: Number of consecutive windows (default: 3)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    status_col = params.get("boiler_status_col", "boiler_status")
    # hw_supply_col = params.get("hw_supply_temp_col", "hw_supply_temp")  # Reserved for future enhancement
    # hw_return_col = params.get("hw_return_temp_col", None)  # Reserved for future enhancement

    # Get thresholds
    max_cycles = params.get("max_cycles_per_hour", 6)
    min_run_time = params.get("min_run_time_minutes", 8.0)
    eval_window_hours = params.get("evaluation_window_hours", 1.0)
    sample_interval = params.get("sample_interval_minutes", 5.0)
    persistence = params.get("persistence_threshold", 3)

    # Extract data
    status = data_df[status_col]

    # Calculate samples per evaluation window
    samples_per_window = int((eval_window_hours * 60) / sample_interval)

    # Detect state changes (ON→OFF and OFF→ON)
    # A cycle is defined as an ON→OFF transition
    status_change = status.diff()
    on_to_off = (status_change == -1).astype(int)  # Boiler turned OFF

    # Count cycles in rolling window
    cycles_in_window = on_to_off.rolling(
        window=samples_per_window, min_periods=samples_per_window
    ).sum()

    # Fault Indicator 1: Excessive cycle count
    excessive_cycling = cycles_in_window > max_cycles

    # Fault Indicator 2: Short run times
    # Calculate run time for each ON period
    # This is more complex - we need to measure duration between ON→OFF
    # Simplified approach: look for short periods of continuous ON status

    # Create groups of consecutive ON periods
    status_groups = (status != status.shift()).cumsum()

    # Calculate run time for each group (in samples, convert to minutes)
    run_times = []
    for idx, row in data_df.iterrows():
        if status.loc[idx] == 1:  # Currently ON
            # Count how many consecutive samples this ON period has been
            group_id = status_groups.loc[idx]
            group_size = (status_groups == group_id).sum()
            run_time_minutes = group_size * sample_interval
            run_times.append(run_time_minutes)
        else:
            run_times.append(0)  # Not currently running

    run_time_series = pd.Series(run_times, index=data_df.index)

    # Short run time flag: when running, run time is below minimum
    short_run_time = (status == 1) & (run_time_series < min_run_time)

    # Calculate percentage of ON time with short run times in window
    short_runs_pct = short_run_time.rolling(
        window=samples_per_window, min_periods=samples_per_window
    ).mean()

    # If >=50% of ON time consists of short runs, flag as problem
    frequent_short_runs = short_runs_pct >= 0.5

    # Primary fault condition: Excessive cycles AND frequent short runs
    fault_condition = excessive_cycling & frequent_short_runs

    # Apply persistence threshold (must occur for multiple consecutive windows)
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
    Generate sample configuration for Boiler Short Cycling detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "Boiler Short Cycling",
        "description": "Detects rapid ON/OFF cycling causing massive efficiency loss and mechanical wear",
        "version": "1.0.0",
        "equipment_type": "Boiler",
        "component": "Control_System",
        "criticality": "high",
        "required_inputs": [
            "boiler_status",
            "hw_supply_temp",
        ],
        "optional_inputs": [
            "hw_return_temp",
            "firing_rate",
        ],
        "params": {
            "max_cycles_per_hour": {
                "name": "Maximum Cycles Per Hour",
                "description": "Maximum acceptable cycles per hour before flagging",
                "type": "int",
                "default": 6,
                "unit": "cycles_per_hour",
                "min": 3,
                "max": 12,
            },
            "min_run_time_minutes": {
                "name": "Minimum Run Time",
                "description": "Minimum acceptable run time per cycle",
                "type": "float",
                "default": 8.0,
                "unit": "minutes",
                "min": 3.0,
                "max": 20.0,
            },
            "evaluation_window_hours": {
                "name": "Evaluation Window",
                "description": "Rolling window for counting cycles",
                "type": "float",
                "default": 1.0,
                "unit": "hours",
                "min": 0.5,
                "max": 4.0,
            },
            "sample_interval_minutes": {
                "name": "Sample Interval",
                "description": "Time between data samples (for run time calculation)",
                "type": "float",
                "default": 5.0,
                "unit": "minutes",
                "min": 1.0,
                "max": 15.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive windows fault must persist",
                "type": "int",
                "default": 3,
                "unit": "windows",
                "min": 2,
                "max": 10,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:Boiler",
            "required_points": {
                "boiler_status": "brick:On_Off_Status",
                "hw_supply_temp": "brick:Supply_Hot_Water_Temperature_Sensor or brick:Hot_Water_Supply_Temperature_Sensor",
            },
            "optional_points": {
                "hw_return_temp": "brick:Return_Hot_Water_Temperature_Sensor or brick:Hot_Water_Return_Temperature_Sensor",
                "firing_rate": "brick:Load_Sensor",
            },
            "relationships": [
                "brick:Boiler brick:feeds brick:Hot_Water_Pump",
                "brick:Hot_Water_System brick:hasPart brick:Boiler",
            ],
        },
        "fault_metadata": {
            "fault_code": "BOILER_SHORT_CYCLING",
            "category": "control_inefficiency",
            "can_suppress": [
                # Hot water temperature instability cascades
                "HW_SUPPLY_TEMP_UNSTABLE",
                "HW_SUPPLY_TEMP_OSCILLATING",
                # AHU heating issues
                "AHU_HEATING_COIL_CONTROL_UNSTABLE",
                "AHU_SAT_FLUCTUATIONS_HEATING",
                # VAV issues
                "VAV_REHEAT_VALVE_HUNTING",
                "VAV_ZONE_TEMP_OSCILLATIONS",
                "VAV_ZONE_TEMP_UNSTABLE",
            ],
            "masked_by": [],  # Distinctive fault, not easily masked
            "causes": [
                "MASSIVE_FUEL_WASTE",
                "ACCELERATED_COMPONENT_WEAR",
                "SYSTEM_TEMPERATURE_INSTABILITY",
            ],
            "estimated_energy_impact": "15-50% efficiency loss, $50,000-$123,000/year fuel waste",
            "comfort_impact": "moderate - temperature instability, occupant complaints",
            "equipment_damage_risk": "HIGH - igniter failure, gas valve wear, fan motor wear",
            "root_causes": [
                "Boiler oversized for actual load (most common)",
                "Low system flow rate",
                "Control differential too narrow",
                "Minimum fire too high for load",
            ],
            "maintenance_action": "Re-tune controls, consider boiler replacement if severely oversized",
            "prevention": "Proper boiler sizing, appropriate control settings, lead-lag sequencing",
        },
    }
