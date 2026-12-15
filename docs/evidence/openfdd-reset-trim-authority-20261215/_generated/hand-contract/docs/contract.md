# RESET-1 / TRIM-1 original hand contract, 2026-12-15

Source-only proposed fixed PostgreSQL profile; no adoption, native implementation,
conformance or pandas equivalence. Educational reference screening, not commissioned
controls. Intake commit e75c9d7be19bb030a7c84059e1121e35b52fe198; exact source hashes
and paths in source-pins.json. Upstream MIT notices remain in the intake. The prose
and histories here are original; no source execution or expected-output generator ran.

## Interface and binding

Actual registry IDs: RESET-1 and TRIM-1. Complete SQL templates, registry and renderer
pin this profile. Upstream output is equipment_id, fault_hours, covered_hours,
active_hours, fault_pct: one row per nonempty equipment partition, unordered. Empty
history emits none. Per-row explanations here are separate instrumentation; keep
original final SELECT intact for later comparisons.

Input history uses input_contract.sql: equipment_id VARCHAR, timestamp_utc UTC
TIMESTAMPTZ, role values DOUBLE PRECISION; scope one tenant/site and cadence.
Proposed fixture admission requires non-NULL identity/time and finite numerical
values; these are domain restrictions, not source validation claims. Duplicate
identity/timestamp pairs are excluded because SQL window ORDER BY has no tie breaker.
NULL measurements are admitted. No hold before first or after final sample exists.

RESET binds own AHU discharge_air_temperature_setpoint (degC, setpoint), own
outdoor_air_intake_temperature (degC, observable intake), not measured SAT or weather.
TRIM binds own measured discharge_air_static_pressure (Pa), not its setpoint, and
already derived discharge_air_static_pressure_reset_request_count (nonnegative numeric
count, not integer-only). VAV aggregation/weighting/missing-box resolution is upstream
binding work, not a control algorithm supplied here. operating_status is resolved
own/feeding run proof. Fan status/command are distinct binary physical roles, not
speed. Fractional .05 samples below are synthetic DOUBLE PRECISION discriminators,
not claims about physical Boolean roles. See independent review role line locators.

## Literal SQL behavior

RESET expected = SAT reference + (positive percent slope /100.0)*(intake OAT-reference
OAT); absolute residual strictly exceeds error. TRIM pressure strictly exceeds high
threshold and request count <=low threshold. Required measurement NULL yields raw0.
No SQL startup delay exists. Run gate enabled at require_run_proof >=.5; enabled row
proof requires operating_status >.05. Status wins over command per row.

RESET current fan must exceed .05 for raw; current fan presence alone suffices for
active if run proof passes. TRIM known stopped fan inhibits raw, both fan fields NULL
permit raw, and active ignores fan. Thus stopped fans can contribute active seconds.
RESET global skip = (enabled AND all operating NULL) OR both fan columns wholly NULL;
TRIM skip = enabled AND all operating NULL. Skip summaries are NULL,0,0,NULL.

Forward hold to next timestamp; final hold0. Nonpositive or >3600s hold0; exactly3600
counts. Only >3600 creates gap_after and resets next streak. Raw transitions reset.
Cumulative streak hold includes current row; confirmed = raw1 AND cumulative >= timer.
Count entire confirmed row hold, no backfill and no partial delay subtraction.
Covered sums all holds; active sums proof-active holds; fault sums confirmed holds.
Hours divide seconds by3600; percent=100*fault/active, zero-active fallback0.

## Fixed controls and admissions

Defaults RESET: confirm_min15, require_run_proof1, reset_err1.666667,
reset_oat_ref18.333333, reset_sat_at_ref11.111111, reset_slope25. Defaults TRIM:
confirm_min30, require_run_proof1, duct_hi335.934, request_lo1. Fixed fan threshold.05,
max gap1h, poll_seconds300. Records declare overrides; unmentioned defaults persist.
Renderer multiplies confirm_min by60. _format_value uses integer text or repr(float),
not six-decimal quantization. Controls are range checked, not snapped to steps.
SQL percent division is NUMERIC /100.0 before double multiplication; preserve order.

Inclusive accepted ranges: RESET err[.277778,5.555556], OAT[10,26.666667],
SAT[7.222222,18.333333], slope[5,100]; TRIM pressure[124.42,746.52], requests[0,10];
both minutes[0,60], proof[0,1]. Finite numeric only: reject bool/string/NULL/NaN/inf,
unknown keys, retired startup_delay_min/minimum_active_coverage_pct. poll_seconds
finite >=1. require_operational_gate aliases proof; explicit require_run_proof wins.
Use default parameter_controls; caller-replaced controls are outside this profile.

Literal renderer records (not executed): every minimum/maximum accepted, outside
rejects; slope25.125, request_lo.75 accepted without snapping; slope25.0000001 stays
25.0000001; proof.49999999999999994 stays that literal, .5 becomes0.5; minutes.125
becomes seconds7.5. alias0/new1 selects1; alias1/new0 selects0. confirm_seconds is an
unknown override, not a minutes alias. Admission failures have no history evaluation.

## Separate source variants and numeric limits

Pandas RESET slope is ratio.25 (Δ°C/Δ°C), SQL percent25; override translation explicit.
Catalog repair sets effective confirmation15/30min; factory5min is not effective.
RESET pandas compute globally selects status if any non-NULL status; SQL falls back
per row. Full pandas runner additionally has fan_running startup300s. Compute-only,
full runner and SQL are separate comparisons with explicit gate/quality settings.
TRIM notebook/tuner fallback and optional-request prose conflict with SQL and registry;
NULL requests do not become zero here. No blanket twin-equivalence claim.

Exact rational expectations and SQL NULL identities are frozen below. Byte-exact
non-skip NUMERIC display scales remain unresolved until separately proved against
pinned PG17.12 formatting authority; do not replace fractions by guessed text.
Literal skip branches 0.0 and zero-denominator COALESCE 0.0 retain that source scale.
Percent operation-order discriminator is a remaining bounded coverage blocker until
independently hand-derived, never learned from a candidate or oracle query.
