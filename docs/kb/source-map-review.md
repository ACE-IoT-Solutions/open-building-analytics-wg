# Source-specific KG1 requirements

All 169 registry entries now have draft rows, including all 146 roles used by the 127
cards. This is representation coverage, not completed KG1 acceptance: 53 rows propose a
point class, 71 retain source-defined signal semantics without an exact class proposal,
and 45 describe configuration, derived values or observations. There are 157 proposed
names; no aliases have been merged and no runtime inputs have changed.

The [coverage report](mapping-coverage.md) separates class proposals from source-defined
requirements. A source-defined signal has an explicit meaning, scope, encoding and cited
interpretation. It cannot yet be selected automatically from a site's Brick classes.
Its eventual matching strategy needs domain review; numeric encoding alone is not a
reason to convert it to Boolean or invent a sensor class.

## Exact source records

The chilled-water, condenser-water and zone-comfort additions link 58 requirements to
exact records in the existing source contracts. `sourceBinding` records a repository
path, SHA-256, JSON Pointer, source-role name and source unit where declared. An existing
contract's canonical-to-source conversion is recorded when present; an absent conversion
or unit declaration stays absent rather than being guessed.

The validator checks the pinned bytes and the selected record's canonical role, source
role, unit and conversion. A different source channel is not an alias merely because
both come from the same pump. These links describe the existing adapters; the KG does
not execute conversions or authorize new numerical behavior.

```mermaid
flowchart LR
  C[Pinned source contract record] --> R[Meaning and representation]
  B[Proposed Brick class and physical scope] --> P[Point requirement]
  R --> D[Domain review]
  P --> D
  D --> M[Future qualified site matching]
```

## Schedule runtime

The command branches retain distinct thresholds: supply-fan command uses >0.05, while
the applicable water-pump and tower-command branches use >0.5. SCHED-247 tests current
at >0.05 A, while SHORT-CYCLE tests >5 A. A generic Boolean run state cannot replace
these inputs. Chiller power stays canonical watts, with the existing source kW adapter.

Zone-satisfied share is a supplied **percent**, with explicit included-zone membership,
comfort band, missing-zone policy, feeder/plant boundary and timestamps. It is modeled
as a derived requirement without inventing an aggregation algorithm.

## Water boundaries

CHW supply/return inputs are absolute Kelvin temperatures at the same explicitly bound
water boundary. They do not assert a chiller inlet/outlet pair. The source Celsius
adapter, proof priority and missing-value branches remain intact.

Condenser-water screening admits several operating-evidence families. A chilled-water
pump channel does not become a condenser-water pump channel by appearing in that rule.
Fan/pump speed feedback is canonical ratio with an explicit percent adapter: source
0.05 percent corresponds to ratio 0.0005. Current, power and flow retain their individual
source units and project-extension disclosures. Physical proof and resolved operating
proof remain distinct requirements.

## Zone comfort

Zone CO2 and humidity now have proposed point classes with a `rec:HVACZone` root. CO2
is a dimensionless mole fraction; humidity is a fraction. Neither is labeled with its
display/source ppm or percent value. Return-air humidity remains a separately scoped
source-defined input. Weather remains provider evidence rather than an intake station.

The numeric/Boolean command and status unions retain their original types. Optional
auxiliary roles whose source requires explicit commissioning keep that requirement;
the KG supplies no guessed carrier, unit, equipment association or global run-proof gate.

## Coil ports and outside-air minimum

Four new coil inlet/outlet classes describe actual air-side connection measurements.
They are distinct from the four qualified entering/leaving reference-station classes.
The preheat outlet has a separate class and explicitly identified preheat-coil scope;
the existing Brick preheat supply-temperature definition refers to before heating.
ECON-5 still requires its outlet and heating-valve evidence to identify the same coil.

The minimum outside-air setting is a fifth numeric configuration property in percent.
It is neither minimum damper position nor an outside-air volume-flow setpoint. Its zero,
missing, out-of-range and positive branches retain ECON-4's source interpretation.

## Remaining acceptance work

Three flow roles retain explicit gaps: own-AHU station versus complete terminal aggregate,
single-zone measurement versus qualified fan-speed estimate, and source FC6's effective
terminal aggregate versus explicit tuner. A station class cannot silently cover all of
these alternatives. Model and qualify each alternative before migration.

The 71 source-defined signals still need reviewed matching strategies. All proposed
classes, equipment scopes and extensions need Andrew Rodgers's domain review. KG1R
remains blocked; this batch changes no card, vector, evaluator, live site binding or
scientific evidence report.
