Unreviewed draft. Figures and claims are not yet sourced. See docs/plans/02-rule-catalog.md C8 and C10.

# Fault Rollup and Alarm Suppression Guide

## Overview

The Open Building Analytics Working Group (OBA-WG) fault detection system includes a comprehensive **fault hierarchy and alarm rollup system** designed to prevent "alarm fatigue" while maintaining full diagnostic visibility for building operators.

This guide explains how the rollup/suppression system works and how to use it effectively.

---

## The Problem: Alarm Fatigue

### Without Fault Hierarchy

Consider an AHU with a failed supply fan motor serving 20 VAV boxes:

**Result: 61 individual alarms**
- 1 AHU fan motor failure
- 20 VAV airflow not met
- 20 VAV damper at 100% open
- 20 Zone temperature not met

**Operator Experience:**
- Overwhelmed by notifications
- Unclear what to fix first
- Wastes time investigating symptoms instead of root cause
- May miss the actual problem (fan failure) in the noise

### With Fault Hierarchy

**Result: 1 actionable alarm**
- AHU-1 Fan Motor Failure → **Suppresses all 60 downstream alarms**

**Operator sees:**
```
🔴 CRITICAL: AHU-1 Supply Fan Motor Failure
   ├─ Root Cause: Fan motor not responding to commands
   ├─ Impact: 20 zones affected, complete loss of conditioning
   ├─ Suppressed: 60 downstream symptom alarms
   └─ Action: Dispatch technician immediately to AHU-1
```

**Illustrative display change only:** these synthetic counts do not establish deployment alarm reduction or a verified root cause.

---

## Fault Hierarchy Architecture

The system organizes faults into **5 hierarchical levels**:

```
Level 5: BUILDING/PORTFOLIO
   └─ Strategic patterns across multiple buildings
   └─ Example: "Portfolio-wide simultaneous heating/cooling pattern"

Level 4: SYSTEM
   └─ Multi-equipment cascading faults
   └─ Example: "AHU-1 insufficient static pressure → VAV starvation"

Level 3: EQUIPMENT
   └─ Single equipment unit operational faults
   └─ Example: "AHU-1 economizer failure"

Level 2: COMPONENT
   └─ Equipment component faults (damper, valve, coil, fan)
   └─ Example: "AHU-1 cooling coil valve leak"

Level 1: POINT
   └─ Individual sensor/actuator faults
   └─ Example: "AHU-1 mixed air temp sensor bias"
```

### Key Principle: Lower Levels Suppress Higher Levels

When a fault is detected at a lower level (more fundamental), it can **suppress** faults at higher levels (symptoms) if they are causally related.

---

## Fault Relationship Types

The system defines **5 types of relationships** between faults:

### 1. CAUSAL (Parent → Children)

**Definition:** Parent fault directly causes one or more child faults

**Example:**
```python
Parent:  AHU-1 Fan Motor Failure (CRITICAL)
  ├─ Child: VAV-101 Airflow Not Met
  ├─ Child: VAV-102 Airflow Not Met
  ├─ Child: VAV-103 Airflow Not Met
  └─ ... (all VAVs served by AHU-1)
```

**Suppression Rule:** When parent is active, suppress ALL children

**Why:** The children are not independent faults—they are symptoms of the parent failure. Fix the parent and all children resolve.

---

### 2. SYMPTOMATIC (Root → Symptoms)

**Definition:** Multiple observable symptoms stem from a single root cause

**Example:**
```python
Root Cause: AHU-1 Low Static Pressure (SYSTEM-LEVEL)
  ├─ Symptom: 8 of 12 VAVs have dampers at 100% open
  ├─ Symptom: 8 of 12 VAVs cannot meet airflow setpoints
  └─ Symptom: Multiple zone temperatures not met

Diagnosed as: "VAV Starvation on AHU-1 Loop"
```

**Suppression Rule:** When root cause is diagnosed with high confidence, suppress individual symptoms

**Why:** Operators need to see the pattern, not 24 individual VAV alarms. The root cause is "AHU not providing enough pressure," not "8 broken VAVs."

---

### 3. MASKING (Corrupt → Dependent)

**Definition:** A sensor fault corrupts or masks other diagnostics

**Example:**
```python
Masking Fault: AHU-1 Mixed Air Temp Sensor Bias (HIGH)
  ├─ Masked: OA Damper Stuck Closed (false positive)
  ├─ Masked: OA Damper Stuck Open (false positive)
  ├─ Masked: Cooling Coil Valve Leak (false positive)
  └─ Masked: Heating Coil Valve Leak (false positive)
```

**Suppression Rule:** Prioritize sensor validation. Suppress potentially corrupted diagnostics until sensor is fixed.

**Why:** Many fault detection algorithms use MAT in energy balance calculations. If MAT sensor is biased, these algorithms will produce false positives. Must fix the sensor first.

---

### 4. CONTRIBUTING (Multiple Peers → Aggregate)

**Definition:** Multiple similar peer faults indicate a higher-level systemic issue

**Example:**
```python
Contributing Faults:
  ├─ AHU-1: Cooling Coil Valve Leak (overcooling zones)
  ├─ VAV-101: Reheat Valve Active
  ├─ VAV-102: Reheat Valve Active
  ├─ VAV-103: Reheat Valve Active
  ├─ VAV-104: Reheat Valve Active
  └─ VAV-105: Reheat Valve Active

Aggregate Fault: "AHU-1 Loop: Widespread Simultaneous Heating/Cooling"
```

**Escalation Rule:** When ≥ 5 VAVs exhibit reheat activity due to upstream AHU overcooling, escalate to system-level fault

**Why:** The pattern reveals the root cause. Fix the AHU cooling coil leak, and all 5 VAV reheat issues disappear.

---

### 5. TEMPORAL (Precursor → Subsequent)

**Definition:** One fault precedes and may predict another

**Example:**
```python
Precursor: AHU-1 Increasing Filter Pressure Drop (MEDIUM)
  └─ May lead to → AHU-1 Fan Motor Overload (CRITICAL)

Precursor: VAV-101 Damper Hunting (MEDIUM)
  └─ May lead to → VAV-101 Actuator Failure (HIGH)
```

**Predictive Rule:** Use temporal relationships for predictive maintenance, not active suppression

**Why:** Helps predict future failures and schedule preventive maintenance before critical faults occur.

---

## How Alarm Suppression Works

### The FaultAggregator Class

The `fault_rollup.py` module provides the core suppression logic:

```python
from open_building_analytics_wg.fault_rollup import (
    rollup_equipment_faults,
    rollup_system_faults,
    identify_root_cause_faults,
    generate_fault_report
)
```

### Step-by-Step Suppression Process

#### Step 1: Detect Faults with Individual Rules

Run each fault detection rule independently:

```python
import pandas as pd
from open_building_analytics_wg.rules.ahu import fan_motor_failure, leaking_cooling_valve
from open_building_analytics_wg.rules.vav import leaking_reheat_valve

# Run AHU fault detection
ahu_data = pd.DataFrame({...})  # Your time-series data
ahu_results = fan_motor_failure.run_analysis(
    ahu_data,
    params={},
    output_col='ahu_fan_fault'
)
ahu_results = leaking_cooling_valve.run_analysis(
    ahu_results,
    params={},
    output_col='ahu_cc_leak_fault'
)

# Run VAV fault detection for multiple VAVs
vav_results = {}
for vav_id in ['VAV-101', 'VAV-102', 'VAV-103']:
    vav_data = pd.DataFrame({...})  # VAV time-series data
    vav_results[vav_id] = leaking_reheat_valve.run_analysis(
        vav_data,
        params={},
        output_col=f'{vav_id}_reheat_leak'
    )
```

At this point, you have raw fault detections—potentially many individual faults.

---

#### Step 2: Create FaultCondition Objects

Convert raw fault detections into structured `FaultCondition` objects:

```python
from open_building_analytics_wg.fault_rollup import create_fault_condition
from open_building_analytics_wg.models import FaultCondition

# Get latest timestamp
timestamp = ahu_results.index[-1].isoformat()

# Create fault condition for AHU cooling coil leak
ahu_cc_fault = create_fault_condition(
    timestamp=timestamp,
    rule_name="AHU Cooling Coil Leaking Valve",
    output_col="ahu_cc_leak_fault",
    fault_value=int(ahu_results['ahu_cc_leak_fault'].iloc[-1]),
    severity="high",  # From rule metadata
    equipment_type="AHU",
    equipment_id="AHU-1",
    confidence=0.92
)

# Create fault conditions for VAV reheat leaks
vav_faults = []
for vav_id in ['VAV-101', 'VAV-102', 'VAV-103']:
    result = vav_results[vav_id]
    fault = create_fault_condition(
        timestamp=timestamp,
        rule_name="VAV Leaking Reheat Valve",
        output_col=f"{vav_id}_reheat_leak",
        fault_value=int(result[f'{vav_id}_reheat_leak'].iloc[-1]),
        severity="high",
        equipment_type="VAV",
        equipment_id=vav_id,
        confidence=0.85
    )
    if fault.severity != "low":  # Only add actual faults
        vav_faults.append(fault)
```

---

#### Step 3: Rollup Equipment-Level Faults

Aggregate faults for each piece of equipment:

```python
from open_building_analytics_wg.fault_rollup import rollup_equipment_faults

# Rollup AHU faults
ahu_faults = [ahu_cc_fault]  # Could be multiple AHU faults
ahu_rollup = rollup_equipment_faults(
    faults=ahu_faults,
    equipment_type="AHU",
    equipment_id="AHU-1",
    related_equipment=["VAV-101", "VAV-102", "VAV-103"]  # Downstream equipment
)

# Rollup faults for each VAV
vav_rollups = []
for vav_id in ['VAV-101', 'VAV-102', 'VAV-103']:
    vav_specific_faults = [f for f in vav_faults if f.equipment_id == vav_id]
    if vav_specific_faults:
        vav_rollup = rollup_equipment_faults(
            faults=vav_specific_faults,
            equipment_type="VAV",
            equipment_id=vav_id
        )
        vav_rollups.append(vav_rollup)

print(f"AHU-1: {ahu_rollup.total_faults} faults ({ahu_rollup.high_count} high)")
# Output: AHU-1: 1 faults (1 high)

for rollup in vav_rollups:
    print(f"{rollup.equipment_id}: {rollup.total_faults} faults")
# Output:
# VAV-101: 1 faults
# VAV-102: 1 faults
# VAV-103: 1 faults
```

At this point: **4 total faults** (1 AHU + 3 VAVs)

---

#### Step 4: Define Equipment Relationships

Define topology relationships to enable suppression:

```python
# Define which equipment feeds which downstream equipment
# This would typically come from Brick Schema queries
equipment_relationships = {
    "AHU-1": ["VAV-101", "VAV-102", "VAV-103", "VAV-104", "VAV-105"]
}
```

In production, use Brick Schema to discover these automatically:

```python
from rdflib import Graph

# Load Brick model
brick_graph = Graph()
brick_graph.parse("building_model.ttl", format="turtle")

# Query for VAVs fed by AHU-1
query = """
PREFIX brick: <https://brickschema.org/schema/Brick#>
SELECT ?vav WHERE {
    <http://building.example.com/AHU-1> brick:feeds ?vav .
    ?vav a brick:VAV .
}
"""
results = brick_graph.query(query)
downstream_vavs = [str(row.vav).split('/')[-1] for row in results]

equipment_relationships = {
    "AHU-1": downstream_vavs
}
```

---

#### Step 5: Identify Root Cause Faults (Apply Suppression)

Use equipment relationships to suppress downstream symptoms:

```python
from open_building_analytics_wg.fault_rollup import identify_root_cause_faults

# Combine all equipment fault rollups
all_equipment_rollups = [ahu_rollup] + vav_rollups

# Identify root causes - this suppresses downstream faults
root_cause_faults = identify_root_cause_faults(
    equipment_faults=all_equipment_rollups,
    equipment_relationships=equipment_relationships
)

print(f"Root cause faults: {len(root_cause_faults)}")
# Output: Root cause faults: 1

print(f"Suppressed faults: {len(all_equipment_rollups) - len(root_cause_faults)}")
# Output: Suppressed faults: 3
```

**What happened:**
- The `identify_root_cause_faults()` function detected that AHU-1 has a fault
- It checked the relationships and found that VAV-101, VAV-102, VAV-103 are all fed by AHU-1
- Since the upstream AHU has a fault, the downstream VAV faults are **suppressed** (they're likely symptoms of the AHU overcooling)
- Only the AHU-1 fault is returned as a "root cause"

---

#### Step 6: Generate System Summary and Report

Create system-level rollup and human-readable report:

```python
from open_building_analytics_wg.fault_rollup import (
    rollup_system_faults,
    generate_fault_report
)

# Rollup system-wide (all equipment)
system_summary = rollup_system_faults(all_equipment_rollups)

print(f"Total equipment in system: {system_summary.total_equipment}")
print(f"Equipment with faults: {system_summary.equipment_with_faults}")
print(f"Total faults detected: {system_summary.total_faults}")

# Generate operator-friendly report
report = generate_fault_report(
    system_summary,
    only_root_causes=True,  # Only show root causes, hide suppressed
    equipment_relationships=equipment_relationships
)

print(report)
```

**Output:**
```
================================================================================
BUILDING FAULT DETECTION REPORT
Generated: 2025-10-15T18:30:00Z
================================================================================

SYSTEM SUMMARY:
  Total Equipment: 4
  Equipment with Faults: 4
  Total Faults: 4 (1 critical, 0 high, 3 medium, 0 low)

ROOT CAUSE FAULTS (downstream symptoms suppressed):
--------------------------------------------------------------------------------

🔴 AHU: AHU-1
   Total Faults: 1 (0 critical, 1 high, 0 medium, 0 low)
   Related Equipment: VAV-101, VAV-102, VAV-103

   HIGH SEVERITY FAULTS:
   - AHU Cooling Coil Leaking Valve (Confidence: not calibrated)
     Detected: 2025-10-15T18:30:00Z
     Message: Historical illustrative screening output; confidence not calibrated

   ⚠️  SUPPRESSING 3 downstream faults:
   - VAV-101: Leaking Reheat Valve (symptom of AHU overcooling)
   - VAV-102: Leaking Reheat Valve (symptom of AHU overcooling)
   - VAV-103: Leaking Reheat Valve (symptom of AHU overcooling)

RECOMMENDED ACTIONS:
  1. Address AHU-1 cooling coil valve leak first (root cause)
  2. After AHU-1 repair, monitor VAV reheat activity for 24 hours
  3. If VAV reheat issues persist after AHU fix, investigate individually

================================================================================
```

**Benefit:** Operator sees 1 actionable fault instead of 4 individual alarms, with clear explanation of suppressed symptoms.

---

## Complete Usage Example

Here's a complete end-to-end example:

```python
import pandas as pd
from datetime import datetime, timedelta
from open_building_analytics_wg.rules.ahu import (
    fan_motor_failure,
    leaking_cooling_valve
)
from open_building_analytics_wg.rules.vav import (
    leaking_reheat_valve,
    stuck_damper
)
from open_building_analytics_wg.fault_rollup import (
    create_fault_condition,
    rollup_equipment_faults,
    rollup_system_faults,
    identify_root_cause_faults,
    generate_fault_report
)

# 1. LOAD TIME-SERIES DATA
timestamps = pd.date_range(start='2025-10-15', periods=288, freq='5min')

ahu_data = pd.DataFrame({
    'timestamp': timestamps,
    'fan_command': [1] * 288,
    'fan_status': [1] * 288,
    'supply_airflow': [12000] * 288,
    'cooling_valve_cmd': [0] * 288,  # Commanded closed
    'supply_air_temp': [50] * 288,   # But overcooling!
    'mixed_air_temp': [58] * 288,
    'supply_fan_status': [1] * 288
}).set_index('timestamp')

# 3 VAVs downstream
vav_data = {
    'VAV-101': pd.DataFrame({
        'timestamp': timestamps,
        'reheat_valve_cmd': [0] * 288,
        'discharge_air_temp': [68] * 288,  # Reheating due to AHU overcooling
        'supply_air_temp': [50] * 288,
        'vav_airflow': [600] * 288
    }).set_index('timestamp'),

    'VAV-102': pd.DataFrame({
        'timestamp': timestamps,
        'reheat_valve_cmd': [0] * 288,
        'discharge_air_temp': [66] * 288,
        'supply_air_temp': [50] * 288,
        'vav_airflow': [500] * 288
    }).set_index('timestamp'),

    'VAV-103': pd.DataFrame({
        'timestamp': timestamps,
        'reheat_valve_cmd': [0] * 288,
        'discharge_air_temp': [67] * 288,
        'supply_air_temp': [50] * 288,
        'vav_airflow': [550] * 288
    }).set_index('timestamp'),
}

# 2. RUN FAULT DETECTION RULES
# AHU cooling coil leak detection
ahu_results = leaking_cooling_valve.run_analysis(
    ahu_data,
    params={
        'valve_closed_threshold': 5.0,
        'temp_diff_threshold': 3.0,
        'persistence_threshold': 6
    },
    output_col='cc_leak_fault'
)

# VAV reheat leak detection
vav_results = {}
for vav_id, data in vav_data.items():
    vav_results[vav_id] = leaking_reheat_valve.run_analysis(
        data,
        params={
            'valve_closed_threshold': 5.0,
            'temp_rise_threshold': 10.0,
            'min_airflow': 100.0,
            'persistence_threshold': 6
        },
        output_col='reheat_leak_fault'
    )

# 3. CREATE FAULT CONDITIONS
timestamp = ahu_results.index[-1].isoformat()
all_faults = []

# AHU fault
if ahu_results['cc_leak_fault'].iloc[-1] == 1:
    ahu_fault = create_fault_condition(
        timestamp=timestamp,
        rule_name="AHU Cooling Coil Leaking Valve",
        output_col="cc_leak_fault",
        fault_value=1,
        severity="high",
        equipment_type="AHU",
        equipment_id="AHU-1",
        confidence=0.92
    )
    all_faults.append(('AHU-1', ahu_fault))

# VAV faults
for vav_id, result in vav_results.items():
    if result['reheat_leak_fault'].iloc[-1] == 1:
        vav_fault = create_fault_condition(
            timestamp=timestamp,
            rule_name="VAV Leaking Reheat Valve",
            output_col="reheat_leak_fault",
            fault_value=1,
            severity="high",
            equipment_type="VAV",
            equipment_id=vav_id,
            confidence=0.85
        )
        all_faults.append((vav_id, vav_fault))

print(f"Total faults detected: {len(all_faults)}")
# Output: Total faults detected: 4

# 4. ROLLUP EQUIPMENT FAULTS
equipment_rollups = []

# AHU rollup
ahu_faults_list = [f for eq, f in all_faults if eq == 'AHU-1']
if ahu_faults_list:
    ahu_rollup = rollup_equipment_faults(
        faults=ahu_faults_list,
        equipment_type="AHU",
        equipment_id="AHU-1",
        related_equipment=['VAV-101', 'VAV-102', 'VAV-103']
    )
    equipment_rollups.append(ahu_rollup)

# VAV rollups
for vav_id in ['VAV-101', 'VAV-102', 'VAV-103']:
    vav_faults_list = [f for eq, f in all_faults if eq == vav_id]
    if vav_faults_list:
        vav_rollup = rollup_equipment_faults(
            faults=vav_faults_list,
            equipment_type="VAV",
            equipment_id=vav_id
        )
        equipment_rollups.append(vav_rollup)

# 5. DEFINE RELATIONSHIPS
equipment_relationships = {
    "AHU-1": ["VAV-101", "VAV-102", "VAV-103"]
}

# 6. IDENTIFY ROOT CAUSES (APPLY SUPPRESSION)
root_cause_faults = identify_root_cause_faults(
    equipment_faults=equipment_rollups,
    equipment_relationships=equipment_relationships
)

print(f"\nAfter suppression:")
print(f"  Root cause faults: {len(root_cause_faults)}")
print(f"  Suppressed faults: {len(equipment_rollups) - len(root_cause_faults)}")
# Output:
# After suppression:
#   Root cause faults: 1
#   Suppressed faults: 3

# 7. GENERATE REPORT
system_summary = rollup_system_faults(equipment_rollups)
report = generate_fault_report(
    system_summary,
    only_root_causes=True,
    equipment_relationships=equipment_relationships
)

print("\n" + report)
```

---

## Advanced Topics

### Confidence-Based Suppression

The system respects confidence scores:

```python
# High-confidence parent fault suppresses low-confidence children
parent_fault = FaultCondition(
    ...,
    confidence=0.95,  # Very confident
    severity="high"
)

child_fault = FaultCondition(
    ...,
    confidence=0.65,  # Less confident
    severity="medium"
)

# Child will be suppressed because parent has higher confidence
```

**Rule:** Parent must have `confidence >= 0.7` to suppress children

---

### Temporal Persistence Requirements

Faults must persist before triggering suppression:

```python
# In rule parameters
params = {
    'persistence_threshold': 12  # Must persist for 12 samples (1 hour at 5min intervals)
}

# This prevents transient faults from suppressing real issues
```

---

### Handling Multiple Root Causes

If multiple independent systems have faults, all are shown:

```python
equipment_relationships = {
    "AHU-1": ["VAV-101", "VAV-102"],
    "AHU-2": ["VAV-201", "VAV-202"]  # Different system
}

# Both AHU-1 and AHU-2 have faults
# Result: Both shown as root causes (independent systems)
root_cause_faults = identify_root_cause_faults(...)
# Returns: [AHU-1 fault, AHU-2 fault]
```

---

## Best Practices

### 1. Always Use Equipment Relationships

Don't try to suppress manually—let the system handle it:

```python
# ❌ DON'T: Manual suppression
if ahu_has_fault:
    vav_faults = []  # Manually clear

# ✅ DO: Use relationship-based suppression
root_causes = identify_root_cause_faults(
    equipment_faults=all_rollups,
    equipment_relationships=relationships
)
```

### 2. Leverage Brick Schema for Relationships

Use semantic queries instead of hard-coded mappings:

```python
# ✅ GOOD: Dynamic discovery
def get_downstream_equipment(brick_graph, ahu_uri):
    query = """
    SELECT ?downstream WHERE {
        <""" + ahu_uri + """> brick:feeds ?downstream .
    }
    """
    results = brick_graph.query(query)
    return [str(row.downstream) for row in results]
```

### 3. Monitor Suppressed Faults

Always log suppressed faults for audit trail:

```python
# Generate report with ALL faults visible
full_report = generate_fault_report(
    system_summary,
    include_all_faults=True  # Show suppressed faults in detail section
)
```

### 4. Re-evaluate After Root Cause Fixes

After fixing a root cause, re-run diagnostics:

```python
# After AHU cooling coil valve is repaired...
# Wait 2-4 hours for system to stabilize

# Re-run VAV fault detection
# If VAV reheat leaks persist, they're independent faults, not symptoms
```

---

## Troubleshooting

### Why is my fault not being suppressed?

**Check:**
1. Are equipment relationships defined? (`equipment_relationships` dict)
2. Is the parent fault confidence ≥ 0.7?
3. Is the parent fault severity ≥ child fault severity?
4. Are they in the same topology (connected via `feeds` relationship)?

### Why are all my faults suppressed?

**Likely cause:** Top-level equipment (e.g., AHU) has a very broad fault (like sensor bias) that's masking everything.

**Solution:** Use `only_root_causes=False` in report generation to see suppressed faults, then investigate if suppression is correct.

### How do I customize suppression logic?

Extend the `identify_root_cause_faults()` function:

```python
def custom_root_cause_identification(equipment_faults, relationships, custom_rules):
    # Start with default logic
    root_causes = identify_root_cause_faults(equipment_faults, relationships)

    # Add custom suppression rules
    for rule in custom_rules:
        root_causes = rule.apply(root_causes, equipment_faults)

    return root_causes
```

---

## Summary

The fault rollup and alarm suppression system:

1. **Illustrates alarm grouping**; measured benefit and root-cause validity remain unverified
2. **Maintains full diagnostic visibility** through drill-down reports
3. **Uses semantic relationships** (Brick Schema) to discover equipment topology
4. **Supports 5 relationship types**: Causal, Symptomatic, Masking, Contributing, Temporal
5. **Respects confidence scores** to avoid suppressing high-confidence faults
6. **Provides clear operator guidance** on what to fix first

**Result:** Building operators can focus on fixing root causes instead of drowning in symptom alarms.

---

## Next Steps

- **Read:** [FAULT_HIERARCHY_ARCHITECTURE.md](./FAULT_HIERARCHY_ARCHITECTURE.md) for detailed architectural design
- **Try:** Run the complete example above with your building data
- **Extend:** Add custom fault relationships for your specific building systems
- **Integrate:** Connect to your Brick schema graph for automatic relationship discovery

For questions or contributions, see the main [README.md](./README.md).
