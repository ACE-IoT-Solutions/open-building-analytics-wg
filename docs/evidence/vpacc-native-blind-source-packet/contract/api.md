# Adopted native API and admission contract

Source-only decisions adopted by Root on 2026-12-15. Public native capabilities
remain unavailable. These educational reference rules are screening logic, not
commissioned controls or compliance/health certificates.

The preserved governing6964 three-channel scope and explicitly credited6994 cold
sign are unchanged. Comfort target equality belongs to the zero band. Signed
negative lower sums compare strictly below negative lower limit after the current
observation. Upper sums compare strictly above the upper limit. There is no
ordinary alarm reset, fourth absolute-flow chart, G36 delay, fan/test/mode gate,
assessment-data fitting or statistical fallback. Positive valid reheat command
forces error and both sums0 after warmup; normalized score is unknown, never
normalization of forced0. Missing temperature cells are irrelevant on that branch;
missing declared columns remain admission errors.

## Exact clock domain

Root's earlier whole-second proposal was corrected after the independently reviewed
preserved operational sampling witness explicitly admitted a fractional origin.
Native/metadata clocks use exact UTC microsecond coordinates and a60,000,000tick
supplied grid anchored at the first observation. A missing multiple step is a gap:
no hold across it; occupancy and channel sums restart at its destination. No
rounding/resampling, synthetic samples or final hold are introduced.

ASCII extended-calendar tokens must match
`YYYY-MM-DDTHH:MM:SS([.,][0-9]+)?(Z|+00:00)` completely before fraction handling.
Calendar years0001..9999 are accepted; no leap second. Up to six fractional digits
supply exact microticks; additional digits must all bezero. Comma is accepted only
after complete grammar validation. There is no host-timezone or pandas nanosecond
restriction. UTC-aware datetime objects preserve their exact calendar microseconds;
naive/nonUTC values refuse. Accepted datetime subclasses must first expose zero
nanosecond remainder when that attribute exists. Reject nonzero remainder before
calendar extraction/conversion; exactly one microsecond remains accepted. Then
extract fields into builtin calendar arithmetic, never .value, floating timestamp()
or subclass subtraction with a narrower nanosecond range. Other ISO variants, Unicode separators and negativezero
offsets are outside this explicit grammar.

Typed binary64 epoch coordinates use exact rational conversion to nearest microtick,
ties-even, exact coordinate reconstruction and adjacent-microtick uniqueness.
Nonfinite, Boolean and ambiguous coordinates refuse. ISO calendar route retains
its full domain and does not inherit the floating-coordinate uniqueness bound.
The approved same-language Python pure clock algorithms were reviewed for this
fit; PostgreSQL numeric/timer/predicate/fold code was excluded.

## Batch, arithmetic and reporting

Stateless Python API: `evaluate_candidate(canonical_id, frame, params=None, *,
vpacc_binding)`, with equivalent typed/JSON frame Rust route. A recalibration is a
new call/state; no carried accumulator state is admitted. Common binding envelope
is required. Explicit structuralfalse omits the channel before reading frame and
requires no fabricated calibration/roles. Return empty per-row arrays with zero
held totals and not_applicable/structural_unavailable.

Available channels require matching hardware/channel/error/quantity/unit/cadence
and commissioned provenance. No calibration numerical defaults. Typed real finite
binary64 cells exclude Boolean/text. Occupancy uses only its declared Boolean or
numeric-zero-one grammar. External aliases/units require an explicit adapter;
materialized canonical role columns remain the native boundary.

Calculate error subtraction then error-minus-mu then sigma division. Calculate
`((S+z)-kPlus)` and `((T+z)+kMinus)`; check every intermediate finite before clamp.
Unrepresentable arithmetic resets only that channel and gives unknown evidence.
Clamp/reset accumulatorzero is positivezero. Finite IEEE underflow is allowed;
no database numeric-underflow rule is imported.

Apply the exact original summary order to positive60second forward intervals:

1. After params/common-envelope admission, structuralfalse returns
   not_applicable/structural_unavailable with empty arrays/zero totals before frame.
2. Available empty history returns not_assessed/no_data.
3. Positive faultSeconds returns fault/null regardless of coverage floor or other
   unresolved evidence.
4. coveredSeconds>0 returns pass/null iff coveredSeconds/activeSeconds >=
   coverageFloor; otherwise not_assessed/insufficient_coverage. This branch is
   exhaustive for positive coverage and NEVER falls through to unresolved reasons.
5. ONLY coveredSeconds=0 and faultSeconds=0 use positive-interval unresolved
   priority: unknown_occupancy, arithmetic_unavailable, missing_required_input,
   input_ineligible, occupied_warmup. Return not_assessed with the first present
   reason. A zero-duration endpoint cannot introduce unresolved held evidence.
6. activeSeconds>0 without an earlier outcome returns not_assessed/no_coverage.
7. Otherwise held known-unoccupied intervals return not_applicable/unoccupied;
   other active0 histories return not_assessed/no_active_time, including single-row
   and gap-only histories.

coverageFloor default0 is an OBA reporting choice, not calibration.
Endpoint instantaneous alarms/crossings never create future held faultduration.

Success keeps policyId/raw/confirmed/diagnostics/summary. The separate vpacc-native-result.schema.json prepares the richer diagnostics ABI;
legacy metadata expectations are a projection only. Adopted fields, decimal-string elapsed microticks and evaluated-pipeline reset
choices are recorded in diagnostics.md. diagnosticsVersion is inside
diagnostics, preserving the five top-level success fields. Peak and crossing
aggregates include endpoint observations and persist across resets. Actual native refusals MUST contain code/path in vpacc-native-result.schema.json.
The old vpacc-vector-expected.schema.json permits optional path ONLY for legacy
metadata expectation projection. Original code-only refusal bytes are unchanged;
that projection schema is not the actual native ABI.
The deterministic refusal phase order and stable pointer conventions are specified below.

## Deterministic refusal and partial arithmetic facts

The exact order is fixed ID (and public availability), params, common envelope
ONLY, structural availability, available-channel thermal pair/roles, calibration,
frame/header/shape/identity, clock, rows. Stop at the first failure. Never apply
the entire conditional binding schema at the common phase: that could incorrectly
report calibration before a bad role. The combined binding schema describes full metadata bindings; it is not a
whole-call native admission gate. This procedural contract owns native phase
selection, structural omission and first failure.

After fixed-ID selection, the existing public availability wrapper still rejects
not_implemented before touching params, frame or binding; this overlay does not change public availability. That shared
wrapper exception remains outside the private candidate result ABI. The private
candidate accepts only the three fixed VPACC IDs. Unknown ID reports unknown_rule
at /ruleId before all other arguments. The JSONL field is ruleId, even though the
Python private argument is named canonical_id; PNNL's conditionId is unrelated.

Params phase: None means no overrides. Only coverageFloor is accepted, default0.
Nonmapping params, an unknown key, a non-real/Boolean/text/nonfinite value, or a value
outside[0,1] reports invalid_parameter. Pointer /params identifies a wrong
container, /params/coverageFloor a bad value, and /params/<escaped-key> an unknown
key. Validate coverageFloor before unknown keys, which are ordered lexically.
Params precede binding and structuralfalse; unavailable hardware cannot hide bad
parameters. There is no calibration parameter fallback.

Common envelope covers ONLY outer object, allowed/required key inventory,
policy/channel/hardware/structural/occupancyEncoding. roles and calibration MUST
be PRESENT, but their entire conditional values and contents are deferred.
Optional temperaturePair content is also deferred. None of those three values
is inspected at the common phase or for a structurally unavailable channel.

| Common failure | Code | Pointer |
|---|---|---|
| Nonobject binding | invalid_configuration | /vpaccBinding |
| Missing/bad policyId or channel, including selected-ID mismatch | invalid_configuration | /vpaccBinding/policyId or /vpaccBinding/channel |
| Missing/nonstring/blank hardwareId | invalid_binding | /vpaccBinding/hardwareId |
| Missing/nonobject structural, missing/bad own qualification, bad/extra flag | invalid_configuration | /vpaccBinding/structural or its field |
| Missing/nonobject occupancyEncoding, missing/bad kind, or extra key | invalid_configuration | /vpaccBinding/occupancyEncoding or its field |
| Missing roles key, not its deferred value | invalid_binding | /vpaccBinding/roles |
| Missing calibration key, not its deferred value | invalid_calibration | /vpaccBinding/calibration |
| Unknown outer key | invalid_configuration | /vpaccBinding/<escaped-key> |

Common field order is policyId, channel, hardwareId, structural, occupancyEncoding,
roles presence, calibration presence, then unknown outer keys lexically. Each
field checks presence then type/domain before moving to the next field. Missing
keys point to that missing key. Structural accepts only the schema's four Boolean
flags; check required own flags in registry order, other known flags in schema
order, then extras lexically. occupancyEncoding checks kind then extras lexically.
Hardware is tested for nonblank content but is never trimmed for identity.
temperaturePair is a known optional outer key; inspect it only for available reheat.

Structural phase selects own explicit flags. False pressureIndependent or
usableHeating, or either false reheatInstalled/dischargeSensorInstalled, returns
not_applicable/structural_unavailable before frame access. All common requirements
and params still apply. No conditional channel role/calibration content is checked
or fabricated for that unavailable channel.

Available phases follow this packet's explicit procedural order: thermal pair,
role map, calibration. The registry declares role inventories and identities; the
binding schema declares field domains. The following procedural order owns the
first native failure and conditional short-circuiting. Reheat pair checks
object, kind, description, servingAhuId in that order. Its full declared shape
applies here, including required servingAhuId (null allowed for own path).
Thermal-pair failures are invalid_binding at its object or first failing field.
Roles first check object and exact registry inventory: missing roles in registry
order, extras lexically, then each role in registry order. A role checks object,
unit, column, then extras. All role-map/unit/column failures are invalid_binding
at the failing field. With calibration PRESENT, a wrong role wins over missing or bad fields
inside that deferred numerical calibration value. A missing outer calibration key
has already failed the common-presence phase. Canonical column/unit identities and physical scope remain unchanged.

Calibration checks object; hardwareId/channel/errorDefinition/quantity/unit/
cadenceSeconds; mu/sigma/kPlus/kMinus/hPlus/hMinus; provenance kind/trainingInterval/
estimator; then extras lexically. Each field checks presence then its declared
contents before the next. All failures are invalid_calibration at that field.
Apply calibration schema constraints ONLY in this owned phase. No commissioning
values are fabricated. Unknown nested keys use their owning phase's code.

The available-channel JSON frame is exactly an object with timestamps, columns
and equipment_ids. All three are required; there are no aliases or broadcasting.
timestamps and equipment_ids are arrays; columns maps string column names to
arrays, all with the same length. Native wire timestamp cells use the exact string
or typed binary64 coordinate domain above. The separate typed-input schema applies
only to metadata fixture files, whose timestamp cells are raw UTC strings; it is
not a narrower replacement for the native frame domain. The native frame requires every selected
canonical role column; unused columns are allowed but must have aligned arrays.
The explicit typed fixture decoder separately requires its pinned exact role
inventory. For the native Python DataFrame, the ORIGINAL INDEX supplies timestamps in
original order; equipment_id and the canonical role columns are required data
columns. A UTC-aware DatetimeIndex is admitted per coordinate, using the explicit
nanosecond guard. A datetime64[ns]-backed index IS accepted when every coordinate
has zero submicrosecond remainder; nanosecond storage dtype alone is not grounds
for refusal. Any nonzero remainder refuses without rounding or casting. An extra timestamp_utc data
column is NOT a clock source, alias or fallback. The CSV adapter explicitly validates
its timestamp_utc/equipment_id headers and sets an OBJECT index from raw timestamp_utc
tokens; the native function never infers that column. This does not change metadata
fixture_admission's explicit CSV-header contract. JSON wire timestamps represent
the original index; equipment_ids represent the required equipment_id column.
No equipmentId, serving-AHU label, binding hardwareId or singleton label may replace
or broadcast equipment_id. Preserve exact raw labels, including distinct 01 and 1.

Frame checks need enough outer shape to enumerate headers; a nonobject frame
fails invalid_configuration at /frame immediately. Check missing role columns in
registry order, then timestamps and equipment_ids: missing_column at the missing
mapped field. Duplicate CSV headers retain existing missing_column semantics.
Wrong containers or unequal array lengths give invalid_configuration at the first
offending container/array; unknown frame keys give invalid_configuration in lexical
order after declared shape. Identity mismatch gives invalid_binding at the first
/frame/equipment_ids/N. Check all shape/identity before clocks. Clock grammar,
precision, nonincrease and offgrid failures give invalid_timestamp at the first
/frame/timestamps/N in original order, before any observation is assessed.

Stable pointers use /ruleId, /params, /vpaccBinding, /frame/timestamps,
/frame/columns and /frame/equipment_ids. Escape each dynamic RFC6901 segment by
replacing ~ with ~0, then / with ~1. No identifier normalization: key a/b~c becomes
/vpaccBinding/a~1b~0c. Actual native error.path is REQUIRED and must be a valid
JSON Pointer. Only the legacy metadata projection permits omission of path.

Examples: private bad coverageFloor plus bad binding/clock returns
invalid_parameter at /params/coverageFloor. With valid params, a wrong flow unit
plus sigma0 returns invalid_binding at /vpaccBinding/roles/flow/unit; calibration
is not reached. Structuralfalse with roles/calibration PRESENT but unusable
conditional content returns structural_unavailable. An unknown outer key still
fails invalid_configuration at that key before the structural return. These are
API ordering examples; they do not author numerical outputs or rich goldens.

Retain successfully computed finite current facts when a later operation fails:
finite error survives normalization failure; finite normalized score survives
accumulator failure. Directional updates are atomic. If either directional
intermediate is unavailable, reset BOTH sums topositive0 and raw/confirmedunknown;
do not publish a partial directional crossing/peak from that failed observation.
Prior observation peaks/counts persist. Forced-open rowReason is null and
resetReasons literal commanded_open_reset. No synthetic initial reset flag exists.
Unknown/unoccupied/warmup shortcircuits do not invent unevaluated channel reasons.
Occupied elapsed is null outside known-occupied state, otherwise an exact decimal
microtick string since the current onset, including warmup and channel holes.

Root adopted diagnostics.validSampleCount as the count of original observations
with known rawBoolean, including valid forced-open rows and zero-hold endpoints.
It is independent of held coverage and is not evidence of complete inputs or health.
All aggregates are batch-global and retain history across resets.

## Adopted JSON number boundary

The transport contract in transport.md is adopted separately
before rich hand expectations. Preserve valid JSON number kind/tokens through
syntax parsing and defer finite binary64 conversion to the phase that consumes
the field. Numeric overflow is not a global malformed-frame refusal and cannot
preempt fixed ID, earlier params/binding or a shortcircuited branch. Params own
invalid_parameter, calibration owns invalid_calibration, clocks own
invalid_timestamp, identities retain invalid_binding. An actually evaluated
unrepresentable numerical observation/reheat command is missing_required_input;
numeric occupancy becomes unknown. Ignored cells are not inspected. This is
input conversion, not arithmetic_unavailable from finite arithmetic.

Finite wire underflow follows binary64:1e-999 becomes+0 and -1e-999 becomes-0.
The resulting domain still applies (for example sigma must remain positive).
Branch tests use the decoded value, never the decimal token's apparent sign or
magnitude. Exact ISO string precision rules are unchanged. NaN/Infinity identifiers
are invalid JSON at the transport syntax boundary, not admitted number tokens.
No eager whole-request numeric conversion may disturb the adopted API order.

## Private return and transport shape

Python evaluate_candidate returns the success dictionary and raises a typed exception
exposing code/path on refusal. Rust returns Result<Value, typed(code,path)>. JSONL
adapters accept one object per line with ruleId, frame, optional params and
vpaccBinding; they serialize exactly the actual native success or refusal envelope
from the result schema. No ordinary exception message, internal primitive code or
SQLSTATE is added. Code/path are owned by the procedural admission phase.

For each selected rule, columns are keyed by the registry canonical column names;
binding role column values must match those names exactly. equipment_id is separate
from numerical columns in the Python frame and equipment_ids in the wire frame.

## Current-cell readiness

After occupancy readiness, require every actually used channel cell to convert to a
finite typed binary64 number, excluding Boolean and text. Missing/null, wrong
numeric type, nonfinite or conversion overflow yields missing_required_input.
For zone assessment, require all three zone/heating/cooling cells first; then an
inverted heatingSetpoint>coolingSetpoint yields input_ineligible. Equality is a
valid comfort band. No physical-range clamp is added to finite temperatures or
flows; zero or negative finite flow and zero target retain signed arithmetic.
For reheat, inspect command before temperatures: a finite value outside[0,100]
yields input_ineligible; zero (including signed zero) selects both temperatures;
positive command within range forces zero without inspecting temperature cells.
An unevaluated branch cannot invent input or arithmetic reasons. Channel-only
resets keep the continuously occupied clock.
