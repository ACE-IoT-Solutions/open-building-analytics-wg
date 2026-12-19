# Complete public boundary v1 — frozen for source/hand review

This extends, and does not replace, the original 28 hand projections at74554556.
Nothing here is implemented, registered, executed or scientifically qualified.
The proposed profile names in CONTRACT.md remain separate pandas/PG identities.
No single-column replacement, proof inference or common-output parity is allowed.

## Public call and preaccess

Proposed exact public operations are evaluate_sensor_sweep_json(selected_id,
profile_id, raw_utf8) and evaluate_sensor_sweep_csv(selected_id, profile_id,
csv_utf8, configuration_utf8). A native typed operation may additionally accept
the same owned plain values, but arbitrary pandas extension objects, caller
methods/proxies or language dataframe coercions are not implied by this wire ABI.
The future idiomatic native implementations own their computation; they do not
call pandas, a database from another language, or a foreign evaluator wrapper.

Order: exact selected rule -> actual installed capability and
source/registry/card resource custody -> exact selected profile -> lexical configuration -> static identity,
units/limits/parameter/binding validation -> input/CSV access -> shape -> clock ->
native science. No caller file, payload, DSN or lazy producer is touched before
availability. An error envelope is returned only for the owned public errors;
process/import/resource failures are retained as failures, not healthy/unknown
science. API cannot guess a source file from an equipment name or open URLs.
Parameters and binding precede CSV opening, matching the existing owned OBA
transport convention. The original reference adapter is separate: it constructs
exact source-native objects after validating a frozen request, not a new oracle
error policy for arbitrary hostile Python objects.

All errors: {profileId, policyId, error:{code,path,message}} with exact closed keys.
Not implemented uses code not_implemented and /ruleId. Other proposed owned codes
are unknown_rule, unsupported_profile, invalid_configuration, invalid_input and
invalid_timestamp. JSON Pointer segments escape ~ and /; unknown field pointers
retain original Unicode, including escaped NUL. Static errors aggregate in
lexical escaped-pointer order; frame shape/clock and source execution errors keep
source order. These are prospective wire rules, not claims that upstream catches
or prioritizes every malformed JSON/CSV in the same way. Literal mixed-defect
expectations must be frozen before such controls are executed. Backend native
failures retain source classification/details separately; no blanket error->NULL.

## Lossless wire values

Strict UTF-8 scalar Unicode; reject raw C0 except JSON whitespace and reject lone
surrogate escapes even in shadowed duplicate members. Paired escapes, escaped
NUL, exact codepoints, null presence and last decoded duplicate ownership remain.
No Unicode normalization/identity trim. Lexical resource policy (proposed depth127)
is explicitly a wire limit, not a claim that source dataframe science needs it.
Numbers retain decimal lexemes until their owned field conversion. Parameters
retain JSON integer-vs-floating spelling where the original params fingerprint
observes it; converting all numbers to f64 before fingerprinting is incorrect.
Scalar cells support null, Boolean, string, integer token and binary64 token.
Additional explicit nonfinite cell tags preserve NaN/+Inf/-Inf without invalid
JSON literals; cell type and original f64 bits, including -0, must survive ingress.
Nonfinite parameter/limit behavior is separately declared per original validation,
not silently copied from sensor-cell behavior. Unknown column keys remain present.

## Pandas profile request

Closed request keys: ruleId, profileId, frames, paramsByRule, context.
frames is an ordered list, including an empty list; each frame has equipmentId,
equipmentKind, equipmentType, siteId, buildingId, pollSeconds, index, columns,
attributes and optional weather. Multiple equipment frames are assessed
independently; a complete result is retained for each, not reduced to a global
fault Boolean. One frame column is a resolved logical role; repeated physical
series per role require distinct frames/resolution, not silent broadcasting.
All source assessable roles, not just temperature/OAT, remain available.

columns maps exact Unicode role/header names to equal-length arrays of typed
scalar cells. Wire series storage is explicitly float64 or object; object carries
the declared plain scalar Boolean/string/integer/float/null values. This native
wire ABI does not claim arbitrary pandas extension/float32/Arrow carrier
compatibility. Its full scientific numeric domain is binary64, matching the
project ABI; no units/role/equipment/value range is reduced to the hand examples. attributes exposes the relevant owned source inputs explicitly:
units_map, role_units, sweep_units (presence, including empty, matters), column_map,
series_ids, sweep_limits, sweep_series, run_proof_resolved and context stamps.
The full role-limit document is validated/normalized by its original schema;
per-sensor own fields override role values, then relevant rule tuner, then
quantity starter. Temperature/humidity/pressure/flow/power keep distinct SI
requirements. Flow/power with no role entry are unassessed; commands/setpoints/
states are excluded by source policy. Wrong/missing units and unknown roles keep their exact source
outcomes. In
particular, a nonempty allowlisted role with wrong/missing units can yield
PASS/zero sweep hours with empty evidence, whereas an unknown-role-only or
all-null frame is SKIPPED_MISSING_ROLES. Do not improve this into NOT_ASSESSED.
No new role/sensor catalog is inferred from header substring alone.

The literal operating_status column is the explicit resolved proof column when
the binding layer has resolved
own/feeding proof. The source docstrings call this “run-proof”, but
RUN_PROOF_COLUMN is literally
operating_status; a hyphenated substitute is not read. run_proof_resolved=true
forbids falling back from a missing
resolved proof to an unrelated status. Otherwise original own status/command
precedence uses the exact catalog. The public binding must separately record
physical source equipment/role/relationship; no discovery by equipment-id text.
A proof at the same timestamp is eligible; original threshold and as-of bound
remain strict where the SQL profile applies them. Missing is not explicit OFF.
STALE does not acquire a proof/confirmation gate.

index is explicitly typed, never inferred from a column called timestamp:
- datetime storage: signed64 ticks as decimal strings, storage unit s/ms/us/ns,
  timezone/null exactly recorded; this preserves the source resolution and NaT
  sentinel separately. UTC text ingress is a convenience adapter with exact
  lexical chronology and parser provenance, not a narrowed microsecond domain.
- non-datetime storage: original plain scalar labels and declared source dtype;
  source sweep time uses row positions * max(pollSeconds,1), not numeric labels.

Keep original stable sorting, duplicate labels/times and reindex/assignment
behavior. Source _index_epoch_seconds explicitly converts to nanoseconds then
f64/1e9: out-of-ns-range source errors must not be changed into a smaller guessed
year domain, silent wrapping, or relaxed f64 clock. Dates/NaT/unsorted/duplicates
need frozen outcomes per declared source runtime. A transport must not fabricate
regular UTC clocks for a positional frame. Arbitrary extension dtypes remain an
explicit unclaimed carrier scope; supported plain dtypes need exact controls; unsupported storage is an owned
invalid_configuration at its dtype pointer, never implicit conversion.

paramsByRule preserves complete source resolved defaults/legacy overrides and
cross-rule context overlays; unknown/retired pandas knobs are not rejected merely
because SQL new-save validation rejects them. context includes source default
require_operational_gates=true, apply_quality=true and skip_weather_merge=false.
Optional weather is passed through the original resolved-frame path. No easier
apply_quality=false parity setting is substituted for the product pandas profile.
The 28 hand cases use no weather, one operating_status proof column, explicit SI OAT and source
normal defaults; other roles/domains require additional controls before port GO.

## Complete pandas result

Success closed keys: profileId, policyId, results. Each ordered frame result has:
- result: every original RuleResult.to_dict key: rule_id, equipment_id, site_id,
  building_id, equipment_type, status, applicable, missing_roles, fault_hours,
  fault_pct, sample_count, fault_sample_count, metrics, evidence, notes,
  params_fingerprint. All nested metric/evidence keys and exact source nulls,
  timestamps, arrays/summary objects and notes are owned, not an S/T projection.
- index: the exact caller index storage record; raw and confirmed: original-order
  nullable Boolean arrays, or null where source has no series (e.g. skips).
- plotSeries: all original source plot series as exact indexed scalar arrays,
  including motor/dewpoint companions when source attaches them; debug: null or
  the complete original debug frame schema/data if source ever supplies it.

Do not replace source metrics with normalized textbook counters. Pandas sweep
fault_hours is MAX per-role hours; row masks are ORs. Generic fault_pct is computed
before sweep override and remains independent of replaced fault_hours/count/status.
Source quality/weather/gate/proof/series identity/fingerprint and evidence summaries
remain distinct. Source notes/timestamp formatting are tied to the qualified
reference dependency epoch. A full new expected envelope must own every field;
original 28 science projections alone do not establish this boundary.

## PostgreSQL profile request and complete result

Closed request keys: ruleId, profileId, relations, parameters, roleLimits, context.
Relations preserve original typed history, sensor_history and sweep_series rows,
including equipment/physical series/role/unit/clock/null/value kinds. Each
relation carries a declared schema and ordered rows; SQL native timestamp/DOUBLE
and NULL semantics are explicit. sensor_history can contain multiple series per
role and multiple equipment IDs; series identity is not deduced from role name.
sweep_series records only actually fetched declared windows, including a fetched
empty result; absence is not inferred to mean fetched. Values are already SI.

Parameters use the exact SQL tuning catalog/default/internal/retired rules;
rendering keeps Decimal half-up six-decimal fragments and real helper DDL.
No native frontend may silently replace a query with pandas's simpler mask.
Original source renderer/proof/role-limit metadata and runtime defaults are
separately pinned. No meter-kind membership is copied from pandas's narrower list.

Success closed keys: profileId, policyId, rows. Each row has all original five
query columns equipment_id, series_id, sensor_role, fault_hours, covered_hours.
The public JSON hour numbers are binary64 projections of original native
NUMERIC/DOUBLE values, with correctly rounded decimal-to-f64 conversion. Native
NUMERIC decimal text, type OIDs and DOUBLE bits are captured separately BEFORE
projection; no original query arithmetic is converted to DOUBLE. This is an
explicit output adapter, not a claim that PostgreSQL returns DOUBLE hours.
Preserve original ORDER BY equipment_id,series_id (ties without source secondary
order need an explicit multiset comparison, not an invented science order).
NULL fault/zero coverage is distinct from no row, healthy zero and source failure.
No raw/confirmed arrays, per-sample SQL diagnostics or generic pandas percentage
are invented for this original aggregate output. If a future trace API is added,
it requires an independent original-source relation witness and separate contract.

## Review gates

The original 28 projections stay byte-identical. Add complete expected envelopes
using independent arithmetic/metadata worksheets, plus separate policy-divergence,
unknown-role/unit/all-missing, two-role, nonfinite/kind, type/index/NaT/duplicate,
proof missing/OFF/as-of and parameter/default/retired controls. Freeze literal
wire requests/adapters and hand outputs before any source/candidate evaluation.
This frozen boundary remains subject to Root review and must not be
advertised as accepted/admitted while any fields or domains are unresolved.

First full-hand envelope proposal is preserved unexecuted: it initially used
the descriptive run-proof column name. Static reading caught that the actual
RUN_PROOF_COLUMN is operating_status. Corrected1 changes only that new request
column and run_proof_source expected metadata; the original28 science packet
and all its expected objects remain unchanged. No source/candidate calls ran.

SQL type finding: EXTRACT(EPOCH) and the duration expressions are NUMERIC on
PostgreSQL17; a binary result cursor may return Decimal rather than float.
The unexecuted actor retains original text/OIDs before the declared JSON output
projection. Source types must be witnessed in preflight; no JSONB transport or
hidden float math substitution is permitted.
