# Four sensor-sweep source contract proposal — no implementation/admission

Pin 16b34032255f76fc4ff527c094c1b63f6f7085bd. Select SV-RANGE, SV-FLATLINE,
SV-SPIKE and SV-STALE as one coherent four-rule batch. SV-RATE/SV-SLEW is deferred
within the 51 backlog: its context-aware quantity/location/state derivative policy
is different from an isolated spike, and the alias is not a 90th registry rule.

## Exact identities proposed for review

Canonical source identities remain openfdd.sv-range, openfdd.sv-flatline,
openfdd.sv-spike, openfdd.sv-stale, with PRIMARY actual pandas cookbook/runner
semantics. For each slug, proposed distinct profile identities are
`openfdd-<slug>-pandas-16b34032-v1` and
`openfdd-<slug>-pg17.12-16b34032-v1` (e.g. openfdd-sv-range-pandas-16b34032-v1).
SQL source aggregate profiles must not inherit the pandas expected objects or
sample-level global verification. These are proposed names only, not registry
entries/cards/statuses/schema edits. Root must approve public contracts first.

## Input/ownership boundary

Pandas takes one already-resolved equipment frame, role columns, units_map,
series_ids, normalized sweep_limits and optional sweep_series requested windows;
proof is separately resolved own/feeding model evidence, not inferred from names.
SQL takes three relations: history(equipment_id,timestamp_utc,operating_status),
sensor_history(equipment_id,series_id,sensor_role,unit,timestamp_utc,value), and
sweep_series(equipment_id,series_id,sensor_role,window_start,window_end). Preserve
all actual groups and distinct point identities. A dataframe has one resolved
column per role; SQL may have multiple series per role. Do not conflate them.

The pinned assessable-role catalog, role_map, per-role SI quantities/units/limits
and per-sensor precedence are part of the authority. Temperature/humidity/
pressure/flow/power are not one dimensionless generic signal; flow and power
need actual declared role limits. Commands/setpoints/states are excluded as
expected-constant signals, not silently judged healthy. SI input is a caller
qualification, not inferred conversion. No fabricated physical sensor location.

Preserve BOTH datetime and non-datetime pandas paths: datetime valid points sort
stably and project ns to f64 seconds; numeric/non-datetime frame labels use row
positions*max(poll,1), not their numeric label deltas. SQL uses timestamptz values.
Duplicate/unsorted/NaT/out-of-range datetime and transport/nonfinite semantics
need explicit source-bound controls before an accepted public ingress contract;
no arbitrary microclock/year cutoff or duplicate exclusion is adopted here.

## Value sweep science

Range: per-role lo/hi and sensor overrides, midpoint/half-width with type scale;
strict outside comparisons; pandas explicitly faults present +/-Inf. Flatline:
continuous segment must reach full window cutoff, include a prior held value
crossing cutoff, span<=tolerance; gap>max silence restarts readiness. Spike:
strict abs(current-previous)>type-scaled limit with an eligible preceding gap;
current proof and, when required, whole-equipment active coverage floor.

SQL proof is bounded-asof (proof rows before same-time sample; strict
proof_epoch>sample_epoch-max_gap). Missing proof with gateon yields NULL fault/
0 covered. Explicit OFF is different from missing proof. Value sweeps remove
literal NULL samples, clip normal holds to max silence, restart confirmation
across larger gaps and discard silence tails from coverage/fault time. A missing
interior frame row can therefore be bridged by a valid held sensor; generic S3
null->unknown semantics are not a substitute. Confirmation includes the whole
current normal hold once the elapsed streak reaches the threshold. Last sample
has no hold. SQL returns per-equipment/point/role aggregate hours only.

## Stale science

No value test, motor proof or confirm timer. Declared successfully fetched series
have requested windows, even no returned samples; unfetched series are not an
assessed population. Window endpoints plus valid points split time; interval
beyond stale_after contributes only the excess as fault, whole window as coverage.
SQL internal relations split actual segment times; its public rows remain aggregates. Pandas raw/confirmed labels identify the
anchor row of an interval containing silence; they are not instantaneous fault
bands beginning at the first point. Neither rule is the project's OBA flatline.

## Policy differences that cannot be erased

1. Registry pandas_function:null does NOT establish no pandas implementation:
   all four are actual CookbookRule registrations with live functions/runner.
2. SQL aggregates by point; pandas publishes ORed row labels and MAX per-role
   fault_hours, not summed/unioned equipment duration. Preserve distinct outputs.
3. Runner first computes generic fault_pct, then overwrites sweep raw/confirmed,
   fault_hours and sample count; it does not recompute fault_pct. A long silence
   can produce positive sweep fault_hours with generic fault_pct 0. Preserve it.
4. Runner's generic missing-role guard requires at least one nonempty sensor.
   Thus an entirely missing frame is skipped even with a declared stale series;
   SQL can assess its declared fullwindow. Do not invent the missing result.
5. SQL render_rule._num rounds limit fragments to six decimals half-up; pandas
   retains binary64 limits. This is a distinct rendering policy; valid higher-precision role/sensor
   overrides can diverge at the threshold. No all-default divergence is claimed.
6. SQL tuning_catalog rejects retired/new-save/unknown controls; pandas exposes
   legacy knobs and _ensure_confirm_param_defaults appends confirm_min even to
   STALE. Fixed SQL FLATLINE confirm 300 and gap 1800 are not user overrides.
   The exposed global spike_scale is documented without SQL effect; actual
   pandas _role_type_scale reads the type key, not a global-scale product.
7. Numeric/non-datetime clock fallback, dtype coercion, unit masks, duplicate
   points/role resolution and nonfinite handling need separate backend witnesses.
   No universal carrier, malformed-input, primitive or per-sample parity claim.

## Frozen hand scope and future gates

hand28.json is 28 newly authored SOURCE-SCIENCE projections: all seven minimum kinds
for each selected rule. Explicit common OAT range override 0..64 degC, flatline
window 900 s/tolerance 1/16 degC, spike 20 degC and cap/stale 1800 s make arithmetic legible.
The explicit pandas overrides and SQL parameter dictionaries use only accepted SQL tuning keys;
FLATLINE fixed confirm 300 remains intact. Full arrays/counts/status and generic
percent are literal expectations; hours carry exact rational worksheets with
predeclared 1e-12 h arithmetic tolerance. They are NOT complete public FDD expected
envelopes, native goldens, new cards or accepted conformance. All are unexecuted.

Before any oracle/candidate/native call: independent source/hand peer review;
freeze exact public input/output/diagnostic/error schemas and metadata/preaccess
selectors with all domains above, literal adapter requests preserving source
science, full expected-envelope projections where independently justified, plus
mixed-role/empty/units/override/clock/threshold/priority adversarial controls.
Root's prospective oracle GO may run only immutable ORIGINAL pinned upstream in
isolated owned tooling AFTER hand freeze, checking hand arithmetic and recording
differences; it must never generate expected values from an OBA candidate.
Keep all implementation availability unclaimed until actual relevant same-vector
native+installed/default/physical gates and current reports qualify the exact
profile. No build, source oracle, dataframe execution, renderer or DB ran here.
