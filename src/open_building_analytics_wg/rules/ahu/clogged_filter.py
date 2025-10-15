"""AHU Clogged Air Filter Detection.

Detects when debris accumulation on air filters restricts airflow, causing
increased pressure drop and forcing the fan to work harder to maintain flow.

Fault Symptoms:
- High differential pressure across filter bank
- AHU struggles to meet airflow/static pressure setpoints
- Fan running at higher speeds to compensate
- Reduced indoor air quality

Criticality: MEDIUM
Economic Impact: $500-$1,500/year from increased fan energy consumption
"""

import pandas as pd


def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Detect AHU clogged air filter.

    Args:
        data_df: DataFrame with columns mapped via params:
            - filter_dp: Filter differential pressure (in. w.c.)
            - Optional: fan_vfd_speed: Supply fan VFD speed (%)
            - Optional: supply_airflow: Supply airflow (CFM)

        params: Dictionary with thresholds:
            - clean_filter_dp: Clean filter pressure drop spec (in. w.c., default: 0.2)
            - dp_threshold_multiplier: Multiplier over clean spec (default: 2.5)
            - max_filter_dp: Absolute maximum pressure drop (in. w.c., default: 1.0)
            - persistence_threshold: Number of consecutive samples (default: 24)

        output_col: Name of output column to add

    Returns:
        DataFrame with output_col added (1 = fault detected, 0 = no fault)
    """
    # Get column mappings
    filter_dp_col = params.get("filter_dp_col", "filter_dp")
    fan_speed_col = params.get("fan_vfd_speed_col", None)
    # airflow_col = params.get("supply_airflow_col", None)  # Reserved for future enhancement

    # Get thresholds
    clean_dp = params.get("clean_filter_dp", 0.2)
    dp_multiplier = params.get("dp_threshold_multiplier", 2.5)
    max_dp = params.get("max_filter_dp", 1.0)
    persistence = params.get("persistence_threshold", 24)

    # Extract data
    filter_dp = data_df[filter_dp_col]

    # Calculate threshold (whichever is more conservative)
    calculated_threshold = clean_dp * dp_multiplier
    dp_threshold = min(calculated_threshold, max_dp)

    # Primary fault condition: filter DP exceeds threshold
    high_filter_dp = filter_dp > dp_threshold

    # Optional: Enhanced detection if fan speed available
    # High fan speed + high filter DP is stronger indicator
    if fan_speed_col and fan_speed_col in data_df.columns:
        fan_speed = data_df[fan_speed_col]
        high_fan_speed = fan_speed > 70.0  # Fan working hard

        # Strengthen fault detection
        fault_condition = high_filter_dp & high_fan_speed
    else:
        fault_condition = high_filter_dp

    # Apply persistence threshold (filters clog gradually)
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
    Generate sample configuration for Clogged Filter detection.

    Returns:
        Dictionary with rule configuration metadata
    """
    return {
        "name": "AHU Clogged Air Filter",
        "description": "Detects when air filters are clogged based on excessive differential pressure across filter bank",
        "version": "1.0.0",
        "equipment_type": "AHU",
        "component": "Air Filter",
        "criticality": "medium",
        "required_inputs": ["filter_dp"],
        "optional_inputs": ["fan_vfd_speed", "supply_airflow"],
        "params": {
            "clean_filter_dp": {
                "name": "Clean Filter Pressure Drop",
                "description": "Pressure drop specification for clean filter",
                "type": "float",
                "default": 0.2,
                "unit": "in_wc",
                "min": 0.05,
                "max": 0.5,
            },
            "dp_threshold_multiplier": {
                "name": "DP Threshold Multiplier",
                "description": "Multiplier over clean filter spec to trigger fault",
                "type": "float",
                "default": 2.5,
                "unit": "dimensionless",
                "min": 1.5,
                "max": 5.0,
            },
            "max_filter_dp": {
                "name": "Maximum Filter DP",
                "description": "Absolute maximum pressure drop threshold",
                "type": "float",
                "default": 1.0,
                "unit": "in_wc",
                "min": 0.3,
                "max": 2.0,
            },
            "persistence_threshold": {
                "name": "Persistence Threshold",
                "description": "Number of consecutive samples fault must persist",
                "type": "int",
                "default": 24,
                "unit": "samples",
                "min": 6,
                "max": 100,
            },
        },
        "brick_schema": {
            "equipment_class": "brick:AHU",
            "required_points": {
                "filter_dp": "brick:Filter_Differential_Pressure_Sensor"
            },
            "optional_points": {
                "fan_vfd_speed": "brick:Supply_Fan_VFD_Speed_Command",
                "supply_airflow": "brick:Supply_Air_Flow_Sensor",
            },
            "relationships": ["brick:AHU brick:hasPart brick:Filter"],
        },
        "fault_metadata": {
            "fault_code": "AHU_CLOGGED_FILTER",
            "category": "maintenance_required",
            "can_suppress": [],
            "masked_by": [],
            "causes": ["FAN_ENERGY_WASTE", "REDUCED_IAQ"],
            "estimated_energy_impact": "500-1500 USD/year",
            "comfort_impact": "low - minimal impact on conditioning",
            "maintenance_action": "Replace air filters",
        },
    }
