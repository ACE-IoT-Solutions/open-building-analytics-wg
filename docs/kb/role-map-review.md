# G36 role-map draft for domain review

This covers all 19 roles used across the 15 `g36.mzvav` cards. It is the first portion of
KG1, not completed catalog-wide acceptance or permission to start KG1R. All 169 roles
now have draft rows; [source-specific requirements](source-map-review.md) distinguish
class proposals from source-defined signals. All rows are **draft**.

```mermaid
flowchart LR
  E[Equipment instance] --> P[Its points and equipment parts]
  P --> I[Input requirements]
  C[Declared configuration and derivations] --> I
  I --> R[Rules with supported inputs]
  R --> F[Shared fault concepts]
  S[Pinned sources and conformance] --> R
  F --> A[Compare alternative checks]
```

This is the intended selection flow, not a running portal feature. The foundation currently
validates the proposed vocabulary and bindings offline.

## Proposed names and scopes

Every physical requirement starts at the evaluated AHU. Point ownership is explicit; points
from another AHU cannot satisfy the requirement. Class prefixes below are `brick:` unless
marked `oawg:`. Local class names become lowercase role identifiers.

| Current input | Proposed role | Equipment context |
|---|---|---|
| discharge_air_static_pressure | supply_air_static_pressure_sensor | Own AHU supply duct |
| discharge_air_static_pressure_setpoint | supply_air_static_pressure_setpoint | Own AHU supply duct |
| supply_fan_speed_command | fan_speed_command | Own AHU's Supply_Fan part |
| supply_fan_operating_status | fan_status | Own AHU's Supply_Fan part; qualified run proof |
| mixed_air_temperature | mixed_air_temperature_sensor | Own AHU mixing section |
| return_air_temperature | return_air_temperature_sensor | Own AHU return stream |
| outdoor_air_temperature_reference | outside_air_temperature_sensor | Qualified physical outdoor reference |
| discharge_air_temperature | supply_air_temperature_sensor | Own AHU supply stream |
| discharge_air_temperature_setpoint | supply_air_temperature_setpoint | Own AHU supply stream |
| air_handling_unit_total_air_volume_flow_rate | supply_air_flow_sensor | Own AHU total supply flow |
| heating_valve_position_command | heating_valve__valve_position_command | Own AHU's Heating_Valve part |
| cooling_valve_position_command | cooling_valve__valve_position_command | Own AHU's Cooling_Valve part |
| cooling_coil_entering_air_temperature_reference | cooling_coil_entering_air_temperature_sensor | oawg class; Cooling_Coil entering side |
| cooling_coil_leaving_air_temperature_reference | cooling_coil_leaving_air_temperature_sensor | oawg class; Cooling_Coil leaving side |
| heating_coil_entering_air_temperature_reference | heating_coil_entering_air_temperature_sensor | oawg class; Heating_Coil entering side |
| heating_coil_leaving_air_temperature_reference | heating_coil_leaving_air_temperature_sensor | oawg class; Heating_Coil leaving side |
| active_minimum_outdoor_air_volume_flow_rate_setpoint | active_minimum_outside_air_flow_setpoint | oawg class; current effective minimum outside-air flow target |
| operating_state | diagnostic_operating_state | Non-point; explicit supplied/derived classifier binding |
| zone_group_mode_last_changed_at | served_zone_groups_last_mode_change_time | Non-point; complete served-zone-group mode histories |

The source registry remains authoritative for units, source aliases and existing grounding.
For example, valve commands remain percent; names changing in the future would not permit
fraction inference, feedback substitution or using a terminal reheat valve.

## Domain questions that remain open

- The four coil-side extensions must distinguish air entering/leaving a particular coil,
  including which coil in equipment with several sections. Supply/return class names alone
  do not establish those positions. Confirm whether the parent and scope are sufficient.
- The active-minimum outside-flow extension means the effective target after arbitration,
  not a design flow, actuator minimum or lower bound on a permitted setpoint. Confirm that
  the proposed term preserves that distinction.
- Generic valve/fan classes are usable only with the equipment relationship and current
  source binding constraints. Plant topology and sensor placement need explicit site binding.
- The operating-state classifier has supplied/derived and topology-specific modes. A fixed
  list of four point classes cannot implement all those modes. The draft records its contract
  and leaves automatic derivation unavailable.
- The latest served-zone-group mode-change timestamp requires all groups' actual histories.
  Missing history remains unknown. A physical status point cannot replace it.

No sign-off is recorded. Resolve the remaining binding and matching questions before the workplan's
catalog-wide KG1 acceptance review; follow the separately required pilot review after KG1R.
