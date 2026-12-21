# APAR and VPACC mapping proposals

These are draft KG1 requirements, not changes to active roles or proof of an installed
site's topology. They supplement the [G36 pilot review](role-map-review.md). All 12 APAR
inputs and all nine VPACC inputs now have proposals, reusing pilot rows where appropriate.
The [coverage table](mapping-coverage.md) counts required and optional inputs together.

```mermaid
flowchart LR
  A[Evaluated AHU] -->|hasPart| D[Outside damper]
  D -->|hasPoint| C[Position command]
  A -->|hasPoint| O[Occupied controller mode]
  A -->|declared property| M[Current minimum mixing command]
  A -->|declared property| T[Fixed-temperature changeover]
  V[Evaluated VAV] -->|feeds| Z[Served rec:HVACZone]
  Z -->|hasPoint| P[Zone temperature and effective targets]
  V -->|hasPart| H[Reheat coil]
  H -->|hasPoint| R[Reheat command and qualified air references]
```

The AHU controller's occupied mode is a status, not human presence. APAR's diagnostic
mode is a supplied classification with its own policy, not a G36 state number. The two
configuration properties above have explicit source descriptions and canonical units;
no point must exist merely because the rule accepts a supplied setting.

## APAR additions

| Current role | Proposed name | Requirement |
|---|---|---|
| outdoor_air_intake_temperature | outside_air_intake_temperature_sensor | Draft intake-specific subclass of Brick outside-air temperature sensor; own AHU intake station |
| outdoor_air_intake_damper_position_command | damper_position_command | Own AHU's `brick:Outside_Damper`; commanded percent, not feedback |
| ahu_occupied_operation_status | occupied_mode_status | Own AHU controller's qualified occupied-operation status |
| apar_operating_mode | apar_diagnostic_operating_mode | Supplied APAR classifier; no automatic derivation |
| effective_minimum_mixing_command_position | effective_minimum_mixing_command_position | Numeric AHU configuration property, percent |
| apar_economizer_changeover_temperature | fixed_temperature_economizer_changeover | Numeric AHU configuration property, degrees Celsius |

The intake-specific proposal prevents a generic shared outdoor reference or weather-service
value from silently satisfying the local-intake requirement. Source aliases, units and
existing Haystack/223 grounding are joined from the unchanged registry.

## VPACC additions

| Current role | Proposed name | Context |
|---|---|---|
| terminal_air_volume_flow_rate | supply_air_flow_sensor | Own terminal; preserve pressure-independent tracking qualification |
| terminal_active_air_volume_flow_rate_setpoint | supply_air_flow_setpoint | Current own-terminal target |
| terminal_occupied_operation_status | occupied_mode_status | Explicit occupied-operation proof; preserve source encoding |
| zone_air_temperature | zone_air_temperature_sensor | This terminal's served `rec:HVACZone` |
| zone_heating_temperature_setpoint | effective_heating_zone_air_temperature_setpoint | Current heating target of the served zone |
| zone_cooling_temperature_setpoint | effective_cooling_zone_air_temperature_setpoint | Current cooling target of the served zone |
| terminal_reheat_entering_air_temperature_reference | heating_coil_entering_air_temperature_sensor | Qualified entering-side thermal-path station |
| terminal_reheat_leaving_air_temperature_reference | heating_coil_leaving_air_temperature_sensor | Qualified leaving-side thermal-path station |
| terminal_reheat_position_command | reheat_command | Explicit percent command; no hydronic actuator type inferred |

Brick 1.5.0 explicitly deprecates `brick:HVAC_Zone` in favor of `rec:HVACZone`.
The replacement's class and spatial ancestry are already in the full pinned Brick file.
The validator accepts that declared spatial class in a path, with an explicit equipment root or a separately declared location root. It rejects deprecated spatial terms and sensor classes used
as path containers. No additional ontology is fetched.

## Review boundaries

- Confirm that the intake-specific extension and occupied-mode bindings preserve APAR's
  local station and controller semantics.
- Confirm that effective zone targets are the intended VPACC targets and that each terminal
  is bound to the actual zone it serves.
- Reheat references identify qualified air stations, not exact coil ports. Serving-AHU
  approximations require their documented thermal path; they are not automatic aliases.
- Reheat command does not imply a valve. Confirm the proposed generic command class and
  preserve the original explicit percent scale.
- The pilot's total-AHU-flow role also permits a qualified complete terminal aggregate.
  Its station proposal does not yet model that alternative; do not migrate the whole role
  as a physical sensor until that separate binding is represented and reviewed.
- Cohorts, utility tables, provider weather feeds and opaque occupancy now have explicit
  non-point draft kinds. Their source names do not establish physical sensor classes.

No domain sign-off is recorded. All 169 registry roles now have draft rows, with
53 point-class proposals and 71 source-defined signals still needing reviewed matching
strategies; [details](source-map-review.md). KG1R remains blocked. Sharing a proposed
name does not establish interchangeable
bindings or numerical equivalence.

## Unitary and source-observation additions

The unitary draft separates heating/economizer and cooling supply-air targets. It introduces
`oawg:Single_Zone_AHU` as an explicit commissioned equipment class; a generic AHU alone does
not prove the single-zone sequence. The current minimum damper endpoint and maximum-cooling
fan reference are supplied settings, not current actuator commands. The diagnostic suppression
status is scoped to the same diagnostic and equipment and does not acquire a physical quantity.

Direct zone temperature inputs use `locationClass: rec:HVACZone`; a location cannot silently
pass as equipment. Zone heating/cooling targets remain generic target classes unless their
source actually requires an effective target. Deprecated zone target aliases are rejected.

The source-observation drafts retain the original names and carrier contracts of weather,
utility, opaque occupancy and fixed-cohort inputs. Explicit provenance/binding is required;
complete membership is additionally required for cohorts. These are proposed non-point
requirements, not assertions that an individual sensor satisfies a whole source interface.

## Signal meaning and representation

`inputKind` describes meaning, not a storage datatype. A status may carry numeric duty,
numeric 0/1, Boolean values, or source-defined tokens. The draft schema now records
`representation` separately: the current registry's value type, canonical unit, allowed
values or carrier union where declared, and a cited source interpretation. Validation
rejects narrowing or changing that contract, including silently replacing numeric duty
with Boolean values. The source predicates remain descriptions; this metadata does not
execute conversions or replace rule logic.

Six schedule-runtime operating proofs now have explicit status semantics, equipment scope
and numeric representations. SHORT-CYCLE classifies values as off at <=0.05, full at
>=0.95 and partial otherwise, and uses clamped fractional duty in weighted on-time.
The schedule rules' first-non-null selection and >0.05 tests are different consumers of
those values. There is no single Boolean interpretation that preserves both uses.
A value of 0.4 held for 60 eligible seconds contributes 24 seconds of weighted on-time;
replacing it with `true` would instead imply 60 seconds and change cycle assessment.

A status or other point-like input can therefore have documented `semantic` meaning,
source scope and representation before an exact Brick class is proposed. Such a row
retains its source name and makes no class or physical station assertion. Assigning a
Brick class remains a separate domain decision; inability to select one does not make
the signal meaningless or force it into a different datatype. Existing numeric status
rows with proposed Brick classes retain their numeric representation as well.

Provider observations, cohorts and opaque occupancy remain distinguished by their actual
source meaning and provenance. Opaque encoding alone does not establish whether occupancy
means a controller mode, sensed presence, schedule or another source concept. That
semantic question must be resolved from evidence rather than inferred from its carrier.
