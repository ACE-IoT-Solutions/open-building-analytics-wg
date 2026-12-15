Historical interface draft. The following examples retain legacy units and APIs; they are not a deployment-readiness claim. See the [C8 audit](../evidence/legacy-c8-reconciliation/review.md).

 # The Open Building Analytics Working Group
 The OBA-WG is made up of practitioners in the building and energy data operations sector. The group is focused on developing a common set of open standards for building analytics. The goal is to enable the development of an interoperable set of tools and services that can be used by building owners, operators, and service providers to improve the performance of their buildings.

One of the first products of the OBA-WG is the [Open-FDD Repo](https://github.com/bbartling/open-fdd), a collection of fault detection and diagnostics (FDD) algorithms that can be used to detect anomalies in building systems. The algorithms are written in Python and are implemented around the ASHRAE Guideline 36 Fault Detection definitions.

The next goal for the working group is defining an analytic rule interface, which will allow sharing of analytic rules across different platforms and system architectures. Below is a straw-man definition of this interface.

Initially we will define these in python, as the python ecosystem brings the richest set of data science tools and is most widely supported in edge and cloud compute environments. Future work might include wrappers for R, Julia, or even a WebAssembly (WASM) implementation.

Assumptions will not be made about ontologies, data models, or streaming vs batch processing.

# Analytics Rule Interface

Each analytic will be a python module that defines the `run_analysis` and the `generate_sample_config` functions with the following signatures:

```python
def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Execute the analytic rule on input data.

    Args:
        data_df: pandas DataFrame with time-series building data
        params: dictionary of rule parameters (thresholds, coefficients, etc.)
        output_col: name of the column to add with analysis results (0=no fault, 1=fault)

    Returns:
        DataFrame with output_col added containing fault detection results
    """
    pass

def generate_sample_config() -> dict:
    """
    Generate a sample configuration showing expected inputs and parameters.

    Returns:
        dict with name, description, version, input column mappings, parameters,
        and metadata including required Brick Schema classes and signal requirements
    """
    pass
```

The output from `generate_sample_config` includes enhanced metadata for fault hierarchy and signal requirements:

```yaml
name: "AHU Cooling Coil Leaking Valve"
description: "Detects when cooling coil valve allows chilled water flow despite closed command"
version: "1.0.0"

# Ontology-agnostic input column mappings
input:
  cooling_valve_cmd: "datapoint_path_or_uuid"
  supply_air_temp: "datapoint_path_or_uuid"
  mixed_air_temp: "datapoint_path_or_uuid"
  fan_status: "datapoint_path_or_uuid"

output_col: "ahu_cooling_coil_leak_fault"

# Tunable parameters with metadata
params:
  valve_closed_threshold:
    name: "Valve Closed Threshold"
    description: "Valve command below this percentage is considered closed"
    type: "float"
    default: 5.0
    units: "percent"
    min: 0.0
    max: 20.0
  temp_diff_threshold:
    name: "Temperature Difference Threshold"
    description: "MAT-SAT difference indicating overcooling"
    type: "float"
    default: 3.0
    units: "degF"
    min: 1.0
    max: 10.0
  min_fault_duration:
    name: "Minimum Fault Duration"
    description: "Fault must persist for this many samples to trigger"
    type: "int"
    default: 3
    units: "samples"
    min: 1
    max: 20

# Brick Schema integration
brick_schema:
  equipment_class: "brick:AHU"
  required_points:
    cooling_valve_cmd: "brick:Cooling_Valve_Command"
    supply_air_temp: "brick:Supply_Air_Temperature_Sensor"
    mixed_air_temp: "brick:Mixed_Air_Temperature_Sensor"
    fan_status: "brick:Supply_Fan_Status"
  relationships:
    - "brick:AHU brick:hasPart brick:Cooling_Coil"
    - "brick:AHU brick:hasPoint ?point"

# Signal requirements for this fault
signal_requirements:
  temporal_resolution: "5min"  # Recommended sampling interval
  data_completeness: 0.95  # 95% non-null required
  sensor_accuracy:
    temperature: "±0.5degF"
    valve_position: "±2%"

# Fault hierarchy metadata
fault_metadata:
  fault_code: "AHU_CC_VALVE_LEAK"
  criticality: "high"
  category: "mechanical_component"
  equipment_type: "AHU"
  component: "cooling_coil_valve"
  can_mask: []  # This fault doesn't mask others
  masked_by: ["SENSOR_MAT_BIAS"]  # Can be false positive if MAT sensor biased
  causes: ["VAV_REHEAT_LEAK"]  # May cause downstream reheat valve activity
  estimated_energy_impact: "2000-8000 USD/year"
  comfort_impact: "moderate"
```

# Fault Hierarchy and Alarm Management

To prevent alarm fatigue and enable root cause diagnosis, the specification includes fault hierarchy metadata. Faults are organized in five levels:

**Level 1: Point-Level Faults** - Individual sensor/actuator failures
**Level 2: Component-Level Faults** - Equipment component issues (damper, valve, coil)
**Level 3: Equipment-Level Faults** - Entire equipment unit operational issues
**Level 4: System-Level Faults** - Multi-equipment cascading issues
**Level 5: Building/Portfolio-Level Faults** - Strategic pattern analytics

## Fault Relationship Types

- **CAUSAL**: Parent fault directly causes child fault(s)
- **SYMPTOMATIC**: Child faults are observable symptoms of root cause
- **CONTRIBUTING**: Multiple peer faults contribute to higher-level issue
- **MASKING**: Sensor fault masks or distorts other diagnostics
- **TEMPORAL**: One fault precedes and may predict another

## Alarm Suppression Strategy

When a parent fault is detected with sufficient confidence, child fault alarms are suppressed to prevent overwhelming operators. For example:

- **AHU Fan Failure** (parent) suppresses all downstream **VAV Airflow Not Met** alarms (children)
- **MAT Sensor Bias** (masking) suppresses potentially false **OA Damper Stuck** and **Cooling Coil Leak** diagnostics
- **VAV Starvation** (system-level) suppresses individual **VAV Damper Stuck** alarms across affected zones

This historical suppression example illustrates a proposed display policy. It establishes neither a measured alarm reduction nor a verified root cause; C10 still requires sourced masking and suppression rules.

## Signal Requirements

Each fault detection rule specifies:

- **Temporal Resolution**: Recommended sampling interval (e.g., 1-5 minutes)
- **Data Completeness**: Minimum percentage of non-null data required (e.g., 95%)
- **Sensor Accuracy**: Required accuracy for each measurement type
- **Brick Schema Classes**: Required point and equipment classes
- **Semantic Relationships**: Equipment topology relationships needed

# Implemented Fault Detection Rules

This repository includes **17 historical fault-screening implementations awaiting C8 reconciliation** covering air-side and water-side HVAC faults:

## AHU Fault Detection Rules (8 rules)

| Rule | Criticality | Economic Impact | Module |
|------|-------------|-----------------|---------|
| **Fan Motor Failure** | CRITICAL | Complete loss of conditioning | `rules.ahu.fan_motor_failure` |
| **Fan Belt Slippage** | HIGH | Unquantified fan-performance concern | `rules.ahu.fan_belt_slippage` |
| **OA Damper Stuck Closed** | HIGH | Unquantified missed-economizing concern | `rules.ahu.oa_damper_stuck_closed` |
| **OA Damper Stuck Open** | HIGH | Unquantified thermal-performance concern | `rules.ahu.oa_damper_stuck_open` |
| **Cooling Coil Leaking Valve** | HIGH | Unquantified simultaneous-conditioning concern | `rules.ahu.leaking_cooling_valve` |
| **Heating Coil Leaking Valve** | HIGH | Unquantified simultaneous-conditioning concern | `rules.ahu.leaking_heating_valve` |
| **Mixed Air Temp Sensor Bias** | HIGH | Corrupts other diagnostics | `rules.ahu.mat_sensor_bias` |
| **Clogged Air Filter** | MEDIUM | Unquantified pressure-drop concern | `rules.ahu.clogged_filter` |

## VAV Fault Detection Rules (5 rules)

| Rule | Criticality | Economic Impact | Module |
|------|-------------|-----------------|---------|
| **Stuck Damper** | HIGH | Severe comfort impact | `rules.vav.stuck_damper` |
| **Damper Hunting/Unstable Control** | MEDIUM | Actuator wear, noise | `rules.vav.damper_hunting` |
| **Leaking Reheat Valve** | HIGH | Unquantified reheat concern | `rules.vav.leaking_reheat_valve` |
| **Failed Airflow Sensor** | HIGH | Severe comfort impact | `rules.vav.failed_airflow_sensor` |
| **Zone Temp Sensor Bias** | MEDIUM | Chronic discomfort | `rules.vav.zone_temp_sensor_bias` |

## Water-Side Fault Detection Rules (4 rules)

The following counts are a synthetic illustration, not measured deployment evidence. Actual relationships and suppression require the separately scoped C10 review. A thermal symptom does not by itself establish a root cause.

| Rule | Criticality | Economic Impact | Cross-System Impact | Module |
|------|-------------|-----------------|---------------------|---------|
| **Cooling Tower Fan Failure** | HIGH | Unquantified thermal-performance concern | Suppresses 200+ downstream air-side alarms | `rules.waterside.cooling_tower_fan_failure` |
| **Chiller Condenser Fouling** | HIGH | Unquantified heat-rejection concern | Marginal cooling capacity issues at peak load | `rules.waterside.chiller_condenser_fouling` |
| **Pump Cavitation** | HIGH | Unquantified equipment-damage concern | Flow instability creates control hunting downstream | `rules.waterside.pump_cavitation` |
| **Boiler Short Cycling** | HIGH | Unquantified cycling and wear concern | Hot water temperature instability cascades to AHUs/VAVs | `rules.waterside.boiler_short_cycling` |

### Cross-System Fault Suppression

Water-side faults implement thermal dependency chains to suppress downstream air-side symptoms:

```
Cooling Tower Fan Failure (1 fault) →
  Chiller Inefficiency (1 symptom) →
    20 AHUs Unable to Cool (20 symptoms) →
      200 VAVs Zone Temp Not Met (200 symptoms)
= 223 Total Alarms

With Cross-System Suppression: 1 actionable alarm
Illustrative alarm counts only; no measured reduction claim
```

For detailed documentation on water-side to air-side fault interconnections, see [WATER_AIR_FAULT_INTERCONNECTIONS.md](./WATER_AIR_FAULT_INTERCONNECTIONS.md).

### Usage Example: Air-Side Fault Detection

```python
from open_building_analytics_wg.rules.ahu import fan_motor_failure
import pandas as pd

# Load your time-series data
data = pd.DataFrame({
    'fan_command': [1, 1, 1, 1, 1],
    'fan_status': [0, 0, 0, 0, 0],  # Status OFF despite command ON
    'supply_airflow': [0, 0, 0, 0, 0]  # No airflow
})

# Run fault detection
result = fan_motor_failure.run_analysis(
    data_df=data,
    params={'min_airflow_threshold': 100.0, 'persistence_threshold': 3},
    output_col='fan_failure_fault'
)

# Check for faults
if result['fan_failure_fault'].sum() > 0:
    print("🔴 CRITICAL: Fan motor failure detected!")
```

### Usage Example: Water-Side Fault Detection with Cross-System Suppression

```python
from open_building_analytics_wg.rules.waterside import cooling_tower_fan_failure
from open_building_analytics_wg.fault_rollup import identify_root_cause_faults
import pandas as pd

# Detect cooling tower fan failure
ct_data = pd.DataFrame({
    'fan_power_or_current': [5.0] * 100,  # Low current (normally 18A)
    'leaving_water_temp': [92.0] * 100,   # High LWT
    'wet_bulb_temp': [75.0] * 100         # Approach = 17°F (excessive)
})

ct_result = cooling_tower_fan_failure.run_analysis(
    data_df=ct_data,
    params={'expected_fan_current': 18.0},
    output_col='ct_fan_fault'
)

# This single water-side fault can suppress 200+ downstream air-side alarms
# Use thermal_dependency_chains to map CT-1 → downstream equipment
thermal_chains = {
    "CT-1": ["CHILLER-1", "AHU-1", "AHU-2", "VAV-101", "VAV-102", ...]
}

# Identify root causes with cross-system suppression
root_causes = identify_root_cause_faults(
    equipment_faults=[...],
    thermal_dependency_chains=thermal_chains
)

# Result: 1 actionable alarm instead of 223!
print(f"Alarms reduced from 223 to {len(root_causes)}")  # → 1
```

For complete documentation on fault rollup and alarm suppression, see [FAULT_ROLLUP_GUIDE.md](./FAULT_ROLLUP_GUIDE.md).

---

# Platform Configuration

A platform that implements this interface will be able to generate a set of inputs for the `run_analysis` function, collect the outputs, and store them in a data store. The platform will also be able to generate a configuration file for the rule based on the `generate_sample_config` function. A configuration for a building in the platform might look like:
```yaml
analytics:
    name: "Rule 1"
    description: "Rule 1 description"
    version: "0.0.1"
    params:
        param1:
        name: "Parameter One"
        description: "Parameter One Description"
        type: "float"
        default: 1.0
        param2:
            name: "Parameter Two"
            description: "Parameter Two Description"
            type: "float"
            default: 2.0
    instances:
    - col_name_one: "datapoint_path_or_uuid"
        col_name_two: "datapoint_path_or_uuid"
        col_name_three: "datapoint_path_or_uuid"
        output_col: "equip_one_rule_one"
        params:
        param1: 1.5
        param2: 2.7
    - col_name_one: "datapoint_path_or_uuid"
        col_name_two: "datapoint_path_or_uuid"
        col_name_three: "datapoint_path_or_uuid"
        output_col: "equip_two_rule_one"
        // this instance will use default parameters
    name: "Rule 2"
    description: "Rule 2 description"
    version: "0.1.3"
    params:
        param1:
            name: "Parameter One"
            description: "Parameter One Description"
            type: "float"
            default: 1.0
        param2:
            name: "Parameter Two"
            description: "Parameter Two Description"
            type: "float"
            default: 2.0
    instances:
    - col_name_one: "datapoint_path_or_uuid"
      col_name_two: "datapoint_path_or_uuid"
      col_name_three: "datapoint_path_or_uuid"
      output_col: "equip_one_rule_two"
      params:
      param1: 1.5
      param2: 2.7
```