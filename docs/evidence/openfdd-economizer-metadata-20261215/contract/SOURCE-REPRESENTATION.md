# Representation, bindings and fixed-profile boundaries

Canonical inputs stay SI: Celsius absolute temperatures, kelvin differences, percent
commands/minimums and dimensionless start/stop proof. Confirmation controls use seconds;
only the versioned adapter maps these once into original confirm_min source minutes.
No fan-speed fraction guessing or Celsius/Fahrenheit conversion is required. Preserve
actual admitted wire values, explicit keys, original rendered literal TEXT/kinds, fixed
constants, source fallback provenance, clock ticks and suppressed/unsuppressed totals.
Public overrides are finite binary64 real numbers, not strings/bools; exact source
renderer bounds and alias/retired handling are preserved in complete records. Step sizes
are UI metadata, not a new integer-grid restriction. pollSeconds defaults300 and proposed
bounded API domain[1,86400] seconds is an OBA limitation, not an upstream maximum.

Use the already reviewed PG17.12 source-number/µtick codec contract at its documented
boundaries. Exact rendered integer/numeric literal routes, integer overflow and NUMERIC
scales matter. Source held sums/confirmation and weather ages use exact microseconds;
rounding modern epoch f64 subtraction is not sufficient. Text UTC finer than microseconds
must refuse before parsing; typed f64 ingress requires unique exact tick reconstruction
and adjacent-collision checks. Duplicate or decreasing equipment times refuse rather
than invent a source ordering. Existing G36 0.2 and AHU15 0.3 are unchanged.

## Required column inventory versus cell behavior

Each records file contains original required/optional lists. Use required-wins dedup for
column presence; preserve original overlap evidence. A required column is not a nonnull
per-row gate. Optional absent roles bind typed NULL, except the caller must explicitly
supply the resolved operating_status provenance when it claims resolution. Do not infer
feeding-equipment or model relationships from a point name. Bind one equipment/context,
preserve exact equipment labels, and reject mixed identities before any predicate.

Qualified roles needing review:

- outdoor_air_intake_temperature is the measured own-AHU BAS intake sensor for1/2/4/5.
- weather_service_air_temperature and weather_service_air_dew_point_temperature are web
  observations for 3/6, never aliases of BAS OAT or return temperature.
- outdoor_air_intake_minimum is a bound percent minimum-OA signal/configuration for 4,
  not actual outside flow and not a flow setpoint inferred from a damper position.
- preheat_heating_coil_outlet_air_temperature is a qualified sensor downstream of the
  preheat coil; do not alias generic MAT/SAT without a documented physical binding.
- heating_valve_position_command for 5 must control the relevant preheat heat source;
  naming alone does not prove that an arbitrary AHU heating coil is the preheat coil.
- supply_fan_command/status are own-AHU start/stop evidence, not fan speed or terminal fan.
- cooling_valve_position_command is the own-AHU cooling demand command for 3.

Preserve each old registry role object; propose new qualified bindings rather than
silently widening existing role meaning. role-audit.json records exact source units and
current registry membership without asserting ontology equivalence.

## Weather sidecar contract — new input shape

Only ECON-3 and6 read the source weather relation. Require an explicitly associated
caller-owned site/context sidecar with UTC microticks and web dry-bulb/dewpoint columns.
The association is metadata, not a tenant-wide join guessed by an implementation. An
empty sidecar is valid; history's bound web columns can still supply values.

For EACH weather variable separately, discard NULL readings, reduce duplicate weather
times with MAX(value), then choose the latest time <= the history row. A same-time
weather sample is eligible. Reject future samples as candidates; carry at age<=1500s
(default 1200 cadence +300 margin), expire strictly later. The two variables may come
from different source timestamps. History nonnull web value wins unconditionally for
that variable; NULL history uses the eligible sidecar value. Do not replace known history
weather with a fresher sidecar, and do not impose unstated age on explicit history data.

There is no SQL relative-humidity→dewpoint derivation in this fixed profile. A caller
may provide externally qualified dewpoint as a distinct sourced observation, but the
native rule must not silently invoke the pandas Magnus route or fetch weather. Preserve
origin/ref tick/age and duplicate MAX reduction as execution provenance. Weather input
is passive data; no browser/API network request belongs in evaluation.

## Contract decisions requested before full vectors

Approve the fixed six-ID profile and source-screening summary adapter; the explicit
weather sidecar with SQL MAX duplicate policy; qualified preheat-command and minimum-OA
bindings; exact SQL equality hole in5 and percent42 in2; retained source NULL-as-false
and unbounded estimated OA fraction; batch-only forward confirmation. Typed arithmetic
overflow should refuse the batch with a stable code, not manufacture unknown/healthy
rows, preserving original PG behavior. These are faithful-source choices, not new
physical clamps. No live schema or native kernel is included in this checkpoint.
