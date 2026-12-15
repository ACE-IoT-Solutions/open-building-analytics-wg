Unreviewed draft. Figures and claims are not yet sourced. See docs/plans/02-rule-catalog.md C8 and C10.

# Water-Side to Air-Side Fault Interconnections

## Overview

Water-side HVAC systems (chillers, boilers, cooling towers, pumps) form the **thermal backbone** of commercial buildings. Faults in water-side equipment create **cascading failures** that manifest as hundreds of air-side alarms—a classic cause of alarm fatigue.

This document defines the **cross-system fault hierarchy** and suppression strategies for managing water-side → air-side fault cascades.

---

## The Thermal Chain of Dependency

```
WATER-SIDE SYSTEM                    AIR-SIDE SYSTEM
┌─────────────────┐                  ┌──────────────┐
│ Cooling Tower   │ ────feeds────▶  │   Chiller    │
│  - Fan Motor    │                  │  - Condenser │
│  - Fill Media   │                  │  - Evaporator│
└─────────────────┘                  └──────┬───────┘
                                            │ feeds
                                            ▼
┌─────────────────┐                  ┌──────────────┐
│  Boiler Plant   │                  │ Chilled/Hot  │
│  - Burner       │ ────feeds────▶  │ Water Pumps  │
│  - Heat Exch    │                  └──────┬───────┘
└─────────────────┘                         │ feeds
                                            ▼
                                     ┌──────────────┐
                                     │     AHU      │
                                     │  - Cooling   │
                                     │    Coils     │
                                     │  - Heating   │
                                     │    Coils     │
                                     └──────┬───────┘
                                            │ feeds
                                            ▼
                                     ┌──────────────┐
                                     │  VAV Boxes   │
                                     │  - Zones     │
                                     └──────────────┘
```

**Key Principle:** A fault at ANY point in this chain propagates downstream, creating symptoms that appear as "faults" in all downstream equipment.

---

## Critical Fault Cascades

### **Cascade 1: Cooling Tower Fan Failure**

**Root Cause:** Cooling Tower Fan Motor Degradation (HIGH criticality)

**Cascade Sequence:**

1. **Cooling Tower (Level 2 - Component)**
   - Fault: Fan motor current draw drops
   - Fault: Fan speed below command (if VFD)
   - Symptom: Leaving water temperature rises

2. **Chiller (Level 3 - Equipment)**
   - Symptom: Condenser entering water temp HIGH
   - Symptom: Condenser refrigerant pressure HIGH
   - Symptom: Chiller "lift" HIGH
   - Symptom: kW/ton degrades (energy waste)
   - Symptom: May trip on high pressure alarm

3. **Chilled Water System (Level 3 - Equipment)**
   - Symptom: Chilled water supply temp rises above setpoint
   - Symptom: Chiller struggles to meet load

4. **AHUs (Level 4 - System - Multiple Equipment)**
   - Symptom: 20+ AHUs detect "chilled water too warm"
   - Symptom: Cooling coil valves driven to 100% open
   - Symptom: Supply air temperature above setpoint
   - Alarm: "Unable to Meet Cooling Load"

5. **VAV Boxes (Level 5 - System - Hundreds of Units)**
   - Symptom: 200+ VAVs receive warm supply air
   - Symptom: Zone temperatures rise above setpoint
   - Alarm: "Zone Temperature Not Met"
   - Symptom: Dampers driven to 100% open

**Total Alarms Without Suppression:** 223+ individual alarms
**Actionable Alarms With Suppression:** 1 alarm (Cooling Tower Fan Motor Degradation)
**Suppression example:** synthetic counts only; no measured alarm-reduction claim

**Suppression Logic:**
```python
if cooling_tower_fan_fault.active and confidence > 0.8:
    suppress([
        all_downstream_chiller_faults,
        all_downstream_chw_pump_faults,
        all_downstream_ahu_cooling_faults,
        all_downstream_vav_cooling_faults
    ])
```

---

### **Cascade 2: Chiller Condenser Fouling**

**Root Cause:** Chiller Condenser Tube Fouling (HIGH criticality)

**Cascade Sequence:**

1. **Chiller (Level 3 - Equipment)**
   - Fault: Condenser approach temperature increases
   - Fault: Chiller lift increases
   - Illustrative symptom: kW/ton above a site-specific baseline
   - Symptom: Chilled water supply temp may rise slightly

2. **AHUs (Level 4 - System)**
   - Symptom: Cooling capacity marginally reduced
   - May trigger alarms during peak load
   - Cooling coil valves more frequently at high positions

3. **VAVs (Level 5 - System)**
   - Symptom: Zone temps harder to maintain during peak load

**Economic impact:** not quantified by this reference library
**Suppression Benefit:** Prevents false diagnosis of "AHU cooling problems"

---

### **Cascade 3: Boiler Short Cycling**

**Root Cause:** Boiler Oversized / Low System Flow (HIGH criticality)

**Cascade Sequence:**

1. **Boiler (Level 3 - Equipment)**
   - Fault: Rapid ON/OFF cycling (>6 cycles/hour)
   - Fault: Short run times (<10 minutes)
   - Symptom: Hot water temperature unstable

2. **Hot Water System (Level 3 - Equipment)**
   - Symptom: Supply temperature fluctuates
   - System cannot maintain stable setpoint

3. **AHUs (Level 4 - System)**
   - Symptom: Heating coil water temperature unstable
   - Symptom: Supply air temperature fluctuates
   - Alarm: "Unstable Heating Control"

4. **VAVs (Level 4-5 - System)**
   - Symptom: Zone temperatures fluctuate
   - Symptom: Reheat valves oscillate
   - Alarm: "Zone Temperature Unstable"

**Economic impact:** not quantified by this reference library
**Suppression Benefit:** Identifies root cause vs. dozens of "temperature control" alarms

---

### **Cascade 4: Chilled Water Pump Cavitation**

**Root Cause:** Pump Cavitation (HIGH criticality)

**Cascade Sequence:**

1. **Pump (Level 2-3 - Component/Equipment)**
   - Fault: High frequency vibration
   - Fault: Fluctuating discharge pressure
   - Fault: Fluctuating flow rate
   - Symptom: Gravel-like noise

2. **Chilled Water Distribution (Level 3 - Equipment)**
   - Symptom: Unstable flow to AHUs
   - Symptom: Pressure fluctuations

3. **AHUs (Level 4 - System)**
   - Symptom: Cooling capacity fluctuates
   - Symptom: Coil performance unstable
   - Alarm: "Cooling Coil Valve Hunting"

4. **VAVs (Level 5 - System)**
   - Symptom: Zone temps unstable
   - Alarm: "Zone Temperature Control Unstable"

**Maintenance concern:** suspected cavitation requires qualified inspection; no time-to-failure or cost estimate is established here
**Suppression Benefit:** Immediate dispatch to pump vs. chasing "control problems"

---

## Fault Hierarchy Extensions for Water-Side Equipment

### **New Equipment Levels**

```
Level 1: POINT-LEVEL
  └─ Water-side sensor faults (flow, temp, pressure sensors)

Level 2: COMPONENT-LEVEL
  └─ Cooling tower fan motor, pump impeller, heat exchanger tubes

Level 3: EQUIPMENT-LEVEL
  └─ Chiller, Boiler, Cooling Tower, Pump (as complete units)

Level 4: SYSTEM-LEVEL (NEW: Cross-System)
  └─ Water-side fault affecting air-side equipment
  └─ Example: "Chiller Plant Degraded → Building-Wide Cooling Issues"

Level 5: BUILDING-LEVEL
  └─ Portfolio patterns (e.g., widespread water quality issues)
```

### **Cross-System Relationship Types**

**THERMAL_DEPENDENCY (Water → Air)**
- Definition: Water-side equipment provides thermal capacity to air-side
- Example: Chiller → AHU Cooling Coils
- Suppression rule: Water-side fault suppresses ALL thermally dependent air-side symptoms

**HYDRAULIC_DEPENDENCY (Pump → Coils)**
- Definition: Pump provides fluid flow required for heat exchange
- Example: CHW Pump → Multiple AHU Cooling Coils
- Suppression rule: Pump fault suppresses coil performance issues

**HEAT_REJECTION_DEPENDENCY (Tower → Chiller)**
- Definition: Cooling tower provides heat sink for chiller
- Example: Cooling Tower → Condenser → Chiller
- Suppression rule: Tower fault suppresses chiller efficiency alarms

---

## Updated Fault Relationship Metadata

### **Water-Side Fault: Cooling Tower Fan Failure**

```python
{
    "fault_code": "COOLING_TOWER_FAN_FAILURE",
    "equipment_type": "Cooling_Tower",
    "component": "Fan_Motor",
    "criticality": "high",
    "can_suppress": [
        # Direct thermal dependencies
        "CHILLER_HIGH_CONDENSER_PRESSURE",
        "CHILLER_HIGH_LIFT",
        "CHILLER_LOW_EFFICIENCY",
        "CHILLER_HIGH_APPROACH_TEMP",

        # Chilled water system
        "CHW_SUPPLY_TEMP_HIGH",

        # All downstream air-side
        "AHU_COOLING_COIL_VALVE_100_PCT",  # All AHUs
        "AHU_UNABLE_TO_MEET_SAT",          # All AHUs
        "VAV_ZONE_TEMP_NOT_MET",           # All VAVs fed by affected AHUs

        # System-level aggregates
        "BUILDING_COOLING_CAPACITY_REDUCED"
    ],
    "thermal_dependency_chain": [
        "Cooling_Tower",
        "Chiller",
        "CHW_Pump",
        "AHU_Cooling_Coil",
        "VAV"
    ]
}
```

### **Water-Side Fault: Chiller Condenser Fouling**

```python
{
    "fault_code": "CHILLER_CONDENSER_FOULING",
    "equipment_type": "Chiller",
    "component": "Condenser",
    "criticality": "high",
    "can_suppress": [
        "AHU_PEAK_LOAD_COOLING_ISSUES",
        "VAV_PEAK_LOAD_ZONE_TEMPS"
    ],
    "masked_by": [
        "COOLING_TOWER_FAN_FAILURE"  # Tower issue looks like fouling
    ],
    "estimated_energy_impact": "5000-15000 USD/year"
}
```

### **Water-Side Fault: Boiler Short Cycling**

```python
{
    "fault_code": "BOILER_SHORT_CYCLING",
    "equipment_type": "Boiler",
    "component": "Control_System",
    "criticality": "high",
    "can_suppress": [
        "HW_SUPPLY_TEMP_UNSTABLE",
        "AHU_HEATING_COIL_CONTROL_UNSTABLE",
        "AHU_SAT_FLUCTUATIONS",
        "VAV_REHEAT_VALVE_HUNTING",
        "VAV_ZONE_TEMP_FLUCTUATIONS"
    ],
    "estimated_energy_impact": "50000-123000 USD/year"
}
```

---

## Implementation Strategy

### **Phase 1: Water-Side Fault Detection Rules**

Implement highest-impact cascading faults first:

1. **Cooling Tower Fan Failure/Degradation** (illustrative grouping only)
2. **Chiller Condenser Fouling** (Common, costly, cascades)
3. **Pump Cavitation** (Critical equipment protection)
4. **Boiler Short Cycling** (Massive energy waste)

### **Phase 2: Cross-System Topology Modeling**

Extend Brick Schema relationships:

```turtle
@prefix brick: <https://brickschema.org/schema/Brick#> .
@prefix : <urn:building#> .

# Cooling Tower feeds Chiller
:cooling_tower_1 brick:feeds :chiller_1 .

# Chiller feeds CHW Pump
:chiller_1 brick:feeds :chw_pump_1 .

# CHW Pump feeds all AHU cooling coils
:chw_pump_1 brick:feeds :ahu_1_cooling_coil,
                         :ahu_2_cooling_coil,
                         :ahu_3_cooling_coil .

# AHUs feed VAVs
:ahu_1 brick:feeds :vav_101, :vav_102, :vav_103 .
:ahu_2 brick:feeds :vav_201, :vav_202, :vav_203 .
:ahu_3 brick:feeds :vav_301, :vav_302, :vav_303 .
```

### **Phase 3: Enhanced Suppression Algorithm**

Extend `identify_root_cause_faults()` to traverse full thermal chain:

```python
def identify_root_cause_faults_cross_system(
    water_side_faults: List[FaultHierarchy],
    air_side_faults: List[FaultHierarchy],
    thermal_relationships: Dict[str, List[str]]
) -> List[FaultHierarchy]:
    """
    Identify root causes considering water→air dependencies.

    Args:
        water_side_faults: Faults from chillers, towers, boilers, pumps
        air_side_faults: Faults from AHUs, VAVs
        thermal_relationships: Map of thermal dependency chains

    Returns:
        Only root cause faults, with downstream symptoms suppressed
    """
    all_faults = water_side_faults + air_side_faults
    root_causes = []

    for fault in all_faults:
        # Check if this fault is caused by an upstream water-side issue
        is_symptom = False

        for water_fault in water_side_faults:
            if fault.equipment_id in thermal_relationships.get(water_fault.equipment_id, []):
                # This fault is downstream of a water-side fault
                is_symptom = True
                break

        if not is_symptom:
            root_causes.append(fault)

    return root_causes
```

---

## Operator Interface Enhancements

### **Cross-System Fault Report Example**

```
================================================================================
🔴 CRITICAL: Root Cause Identified - Water-Side Equipment Failure
================================================================================

ROOT CAUSE: Cooling Tower CT-1 Fan Motor Degradation
  Equipment: Cooling_Tower_1
  Component: Fan_Motor
  Detected: 2025-10-15T18:45:00Z
  Confidence: not calibrated

  Symptoms Observed:
  ├─ Fan motor current: 12.3A (Expected: 18.5A) - illustrative comparison, not a field measurement
  ├─ Fan speed: 720 RPM (Command: 1080 RPM) - Belt slippage suspected
  └─ Leaving water temp: 89°F (Expected: 78°F) - 11°F above normal

CASCADING IMPACT ANALYSIS:
┌─────────────────────────────────────────────────────────────────┐
│ SUPPRESSED: 223 downstream symptom alarms                       │
├─────────────────────────────────────────────────────────────────┤
│ Chiller Plant:                                                  │
│   └─ Chiller CH-1: High condenser pressure (symptom)           │
│   └─ Chiller CH-1: kW/ton above illustrative baseline (symptom)               │
│   └─ CHW supply temp 48°F (setpoint 42°F) (symptom)            │
│                                                                  │
│ Air Handling Units: (20 affected)                               │
│   └─ AHU-01 through AHU-20: Unable to meet SAT (symptoms)      │
│   └─ All cooling coil valves at 100% (symptoms)                │
│                                                                  │
│ VAV Terminal Units: (187 affected)                              │
│   └─ VAV-101 through VAV-287: Zone temps above setpoint        │
│   └─ Estimated occupants affected: 850                          │
└─────────────────────────────────────────────────────────────────┘

RECOMMENDED ACTIONS:
  1. IMMEDIATE: Inspect Cooling Tower CT-1 fan motor
  2. Check fan belt tension and condition
  3. Verify VFD output matches command
  4. If belt slippage: Replace belt (2-hour repair)
  5. If motor failure: Dispatch emergency motor replacement

ECONOMIC IMPACT:
  ├─ Energy and cost impact: not quantified
  ├─ Comfort impact: 850 occupants in 187 zones
  └─ If unresolved: Potential chiller high-pressure trip (building shutdown risk)

RESOLUTION VERIFICATION:
  After repair, verify:
  ├─ Cooling tower leaving water temp returns to 78°F±2°F
  ├─ Chiller kW/ton returns to baseline (0.65 kW/ton)
  ├─ CHW supply temp achieves 42°F setpoint
  └─ All 187 VAV zone temps return to setpoint within 2 hours

================================================================================
```

---

## Alarm Fatigue Prevention Metrics

### **Without Cross-System Suppression**

**Scenario: Cooling Tower Fan Failure**

| System Level | Alarms Generated | Operator Action |
|--------------|------------------|-----------------|
| Cooling Tower | 3 | Investigate tower |
| Chiller Plant | 12 | Investigate chillers |
| CHW Pumps | 2 | Investigate pumps |
| AHUs (20 units) | 40 | Investigate 20 AHUs |
| VAVs (187 units) | 187 | Investigate 187 VAVs |
| **TOTAL** | **244** | **Hours of wasted effort** |

**Operator Experience:** Overwhelmed, unclear where to start, likely investigates symptoms first

---

### **With Cross-System Suppression**

**Scenario: Same Cooling Tower Fan Failure**

| System Level | Visible Alarms | Suppressed | Operator Action |
|--------------|----------------|------------|-----------------|
| Cooling Tower | 1 | 0 | Fix fan motor |
| Chiller Plant | 0 | 12 | None (symptom) |
| CHW Pumps | 0 | 2 | None (symptom) |
| AHUs | 0 | 40 | None (symptom) |
| VAVs | 0 | 187 | None (symptom) |
| **TOTAL** | **1** | **241** | **Fix root cause** |

**Synthetic alarm counts only; no measured reduction claim**
**Operator Experience:** Clear diagnosis, immediate action on root cause

---

## Summary

Cross-system fault suppression is **critical** for preventing alarm fatigue in commercial buildings:

1. **Single water-side fault** can create **200+ air-side alarms**
2. **Thermal dependency chain** requires topology-aware suppression
3. **Suppression effectiveness** requires separately measured evidence and C10 review
4. **Root cause diagnosis** enables immediate, effective repairs
5. **Energy impact** is not estimated by these reference screens

**Next Steps:**
1. Implement water-side fault detection rules (see `rules/waterside/`)
2. Extend `fault_rollup.py` with cross-system suppression
3. Model thermal dependencies in Brick Schema
4. Test with real building data showing cascades
5. Validate alarm reduction metrics

For implementation details, see:
- `rules/waterside/` - Water-side fault detection rules
- `fault_rollup.py` - Cross-system suppression engine
- `FAULT_ROLLUP_GUIDE.md` - General suppression documentation
