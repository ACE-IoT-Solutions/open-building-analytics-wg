# Proposed fixed SQL profile ABI v1

Profile ID: openfdd-reset-trim-pg17.12-fixed-v1. This is a proposed source-only
native boundary for independent writers, not production capability. Rules are
educational reference screening logic, not commissioned controls. Actual upstream
registry IDs are RESET-1 and TRIM-1. No equivalence with pandas is asserted.

Authority: source-pins.json locates exact OpenFDD intake witnesses at commit
e75c9d7be19bb030a7c84059e1121e35b52fe198. source/ preserves those bytes, including
original SQL final SELECTs, tuning/defaults, renderer, required-role registry,
role vocabulary, runner and pandas variant witnesses. The intake upstream/LICENSE
retains MIT terms. pg/ preserves PostgreSQL17.12 sources at commit
702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85, with original metadata and notices.
Large preserved source witnesses are allowlisted by their metadata and hashes;
authored profile files each remain below500 lines. Do not run SQL to derive rules.

## Request shape

One request is a JSON object with exactly profile_id, rule_id, poll_seconds,
parameters, history. profile_id equals the ID above; rule_id is one of the two
registry IDs; poll_seconds finite numeric>=1 (default ABI callers must supply300).
parameters is an object of source tuner overrides, not SQL placeholder names.
history is an array of row objects {equipment_id,timestamp_utc,values}.
Identity is a nonempty string; time is a canonical UTC ISO timestamp ending Z,
with zero through six fractional digits. A row's values object maps admitted source
role names to finite JSON numbers or null. JSON booleans and strings are not numeric.
Missing optional role keys mean SQL NULL. Missing required role keys are also SQL
NULL for the bounded history relation: registry binding completeness is a distinct
physical-adoption decision, not a reason to invent data or skip SQL NULL behavior.
Unknown values keys are rejected. Extra admitted sentinel columns remain unused.

Input is one site/tenant/cadence. Row order is arbitrary; windows sort by timestamp
within equipment. Duplicate equipment/instant pairs reject, including alternate
fractional spellings of the same instant. This admission resolves source ordering
ambiguity; upstream SQL does not itself reject duplicates. No resampling, row
completion, implicit clock endpoint, last-row extension or cross-equipment hold.
Negative pressure/temperature numerical values are not generic parser failures;
physical suitability is separate. Derived request counts must be nonnegative
where non-NULL under this proposed physical binding. Synthetic fractional run/fan
values are admitted for threshold discrimination; real bindings remain binary.

## Binding registry

bindings.json defines own AHU qualified roles. RESET: own discharge temperature
setpoint degC, own intake temperature degC; measured SAT/weather cannot substitute.
TRIM: own measured discharge static pressure Pa and already-derived numeric request
count; static setpoint cannot substitute. Request count is not constrained to
integers. No per-VAV control, aggregation or missing-box policy is inferred.
operating_status must be resolved upstream from own status/command/feeding equipment;
supply fan status and command are separate source roles, not speed percentage.

## Parameter normalization and validation

Default controls are exactly source/tuning/reset-1.json and trim-1.json. Only the
default parameter_controls interface is admitted. The ABI excludes replacement
parameter_controls, role_limits and zone_band. require_operational_gate aliases
require_run_proof when present; the new name wins even if alias value is invalid
because discarded alias values never reach value validation. Both old startup_delay_min
and minimum_active_coverage_pct are retired and reject. Unknown keys reject.
confirm_min is minutes, not seconds. Bounds inclusive; no step snapping, epsilon,
six-decimal quantization, or range clamping. Integer numeric literals render as
integer text; other values use Python-compatible shortest roundtrip float repr.
confirm_min is first multiplied by60 in binary64 as the source renderer does.
Saves are numbers only; bool/NaN/inf reject even for Boolean-kind controls.

Source renderer error precedence must remain visible: rule lookup, poll finite/range,
alias normalization, retired keys in declared order, then remaining override entries
in input insertion order (unknown, numeric type/finite, range, in that order).
Source file render_rule.py lines139-169 pins that sequence. Runtime constants
are loaded before controls; fixed guards are not user overrides. Source errors
are surfaced by the stable ABI codes below; strings need not copy Python prose.

Proposed deterministic ABI preflight order (additional to source renderer):
1. Top-level JSON shape/exact keys/profile/rule, then poll, then parameters using
   the source sequence above. All these precede history validation.
2. Validate history array and each row in original input order: exact row keys,
   identity, time syntax/calendar/microsecond precision, values object, admitted
   role names in insertion order, numeric type/finite, request nonnegative.
3. Detect duplicate equipment/UTC instant pairs in input order after all row shapes
   validate. Do not require uniform cadence or reject long gaps; SQL handles gaps.
No output on failed admission. Stable error object: {error:{code,path}}, where
path is JSON Pointer. Codes: shape, profile, rule, poll, retired_parameter,
unknown_parameter, parameter_number, parameter_range, equipment, timestamp,
unknown_role, role_number, request_count, duplicate_timestamp. These wrapper codes
and ordering are proposed profile policy, not claimed upstream SQL validation.

## Complete native response contract

Success JSON contains exactly timeline and source_summary. timeline has one record
per original input row in original input order, carrying equipment_id,timestamp_utc,
raw_fault,proof_active,held_seconds,gap_after,streak_elapsed,confirmed. Flags are0/1.
held_seconds/streak_elapsed are exact elapsed-second JSON numbers in this bounded
microsecond clock domain; no rounded hours feed confirmation. Rows need internal
stable mapping back to input order after partitioned window sorting. Trace is
separate explanatory instrumentation; it is not an upstream output extension.

source_summary is an array of one object per equipment with exactly equipment_id,
fault_hours,covered_hours,active_hours,fault_pct. Arrays compare by equipment identity;
order unspecified. Every non-NULL measure is a JSON string containing exact source
PostgreSQL NUMERIC text, preserving all trailing zeros. SQL NULL is JSON null,
never string "NULL", "null", empty text, NaN or an omitted key. Empty input emits
both arrays empty. Global skip has null fault fields and literal-scale coverage/
active zeros. Non-skip zero seconds and literal fallback zeros remain distinct
text identities; implement the source numeric display arithmetic below.

## Screening and held state

Read complete SQL templates as primary authority. RESET status-first per-row fan
fallback is unknown when both NULL; TRIM known stopped fan inhibits raw but missing
both permits it. Enabled proof gate is REQUIRE_RUN_PROOF>=.5; current run threshold
>.05. RESET global skip additionally requires some fan evidence anywhere even with
proof disabled. RESET active requires current fan presence, not current fan-on;
TRIM active ignores fan. Missing required measurements yield false raw but may
contribute covered and active time. Coverage is elapsed input coverage, not health.
Neither SQL template has a startup delay.

RESET positive percent slope is divided as NUMERIC /100.0, then converted to
binary64 before mixed arithmetic with double history. Preserve distinct subtraction,
multiplication, addition, subtraction, abs and strict comparison, with correctly
rounded decimal input conversion and nearest/ties-even binary64, no reassociation,
contraction or tolerance. TRIM uses measured pressure strict>high, requests<=low.

Forward holds use next timestamp within equipment. Final, nonpositive and intervals
>MAX_GAP_HOURS*3600 yield zero; only >max marks gap_after. Equal max counts. Raw
transitions or prior long gap restart streak. Confirmation includes current hold
and compares >=CONFIRM_SECONDS. Only current confirmed holds count, wholly; no
backfill or partial subtraction. Summaries use the exact source SELECT.

## PostgreSQL numeric text primitive

PG timestamp interval EXTRACT epoch yields NUMERIC seconds display scale6;
zero-hold branch literal0.0 scale1. CASE retains the selected numeric display
scale; SUM retains max selected input scale. Multiply scales add. For division,
normalize base10000 digits, keeping decimal display scale separately. Let w be
weight, f firstdigit, normalized zero=(0,0). qweight=wN-wD-(fN<=fD).
Output scale=min(1000,max(16-4*qweight,input display scales,0)). Round at that
scale to nearest with ties away from zero and print every fractional digit.
Do not reduce fractions then guess scale. Hour denominator is numeric3600.0.
Percent is numeric100.0 times fault seconds divided by NULLIF(active seconds,0.0),
not rounded hours. Zero active chooses literal COALESCE0.0; global skip selects
literal0.0 coverage/active arms. See pinned PG numeric.c select_div_scale,
round_var/get_str_from_var, timestamp.c interval_part_common and pg catalogs.

## Separate upstream variants

Pandas registration uses RESET ratio slope .25; SQL percent25 requires explicit
translation. Catalog repair sets confirmation15/30min. Pandas RESET compute
chooses status column globally if any status exists, while SQL falls back per row.
Full pandas runner applies fan_running startup300s absent SQL. TRIM notebook/tuner
fallback wording does not override current SQL's required non-NULL request count.
No compute/full-runner or whole-pipeline equivalence is inferred.

No histories, expected outputs, numeric example tables, hand cases, private verify
code or serializer are part of this source-only writer packet. Approved same-language
clock/numeric source subsets may only be added after separate root review. Do not
read existing profile folds, detectors, candidate implementations or held cases.


## Additive transport-schema correction, 2026-12-15

This paragraph supersedes any inference that request.schema.json validates tuner
scalar types before source normalization. The parameters schema declares an object
whose values may be any JSON token. It is a transport shape, not semantic admission.
Unknown keys, retired keys and invalid surviving scalar values can pass this shape
and must still fail semantic preflight with the documented source error order.
Canonical JSON Boolean controls still fail semantic parameter_number validation;
transport-shape acceptance does not make them numeric controls.

The exact source render_rule.py:148-151 pops require_operational_gate and uses
setdefault(require_run_proof, legacy) before numeric checks at164-169. Thus when
an explicit canonical key exists, an invalid alias token is discarded and never
validated. Without the canonical key, that token is moved to the canonical key
and undergoes normal unknown/type/finite/range checks. Do not validate alias scalar
types first. Retired-key checks still precede remaining override value checks;
remaining surviving entries retain source insertion order. All other ABI policy,
source pins, clocks, screening, output types and physical bindings remain unchanged.

This amended schema/ABI is an additive correction to the preserved original packet;
it changes no source witness, hand record, expected output or implementation.


## Additive source execution-error correction

EXECUTION-ERRORS.md is additional normative source authority. Reached PostgreSQL
float overflow/underflow errors produce exactly
{"error":{"code":"source_execution_error","path":"/history","sqlstate":"22003"}}.
No partial timeline or summaries accompany failure. This differs from admission;
finite admitted inputs can still reach an overflow. Preserve the source CASE and
COALESCE branch boundaries; never eagerly evaluate a guarded residual or assume
an outer CASE suppresses aggregate inputs. The note pins checked operations,
SQLSTATE, executor rules, planning/Boolean caveats and actual global-skip proof.
Existing admitted controls make RESET multiplication-underflow unreachable; the
source primitive check remains authoritative without inventing an in-scope case.
