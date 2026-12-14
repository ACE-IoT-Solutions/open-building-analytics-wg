# G36 operating-state contract — specification 0.2.0

The classifier API is frozen as g36-mzvav-state-1. Gated measurement/summary semantics below
are the approved M2 contract. This document adds no fault-condition implementation or catalog card.
Existing cards retain their legacy smoothing behavioral path through the metadata-only0.2 migration.
State derivation belongs at the input binding boundary, outside numeric rule parameters.

## Sources and interpretation

Public Addendum u to G36-2018, §§5.16.14.2–.4 and their tables, defines three AHU topology
classifiers. Its following explanation distinguishes diagnostic AHU states from zone-group modes.
State 5 is the residual known state, including possible simultaneous heating/cooling or normal
warm-up/dehumidification. It is not a replacement for missing observations.

Public Addendum s to G36-2018, §5.16.2.3(a1,b1–b3), describes modulation of MaxRA-P and MinOA-P
for minimum outdoor airflow control. Do not replace these potentially changing controller
endpoints with a design constant or physical actuator bound without an explicit site assertion.

Pinned LBNL Buildings 13.0.1 at commit 3a4069890867437c9d23780f289de1d01d68d442 corroborates
this distinction: Economizers/Subsequences/Limits/Common.mo has fixed physical-bound parameters
but changing yOutDam_min/yRetDam_max outputs driven by its minimum-airflow control loop.
Economizers/Controller.mo routes these into modulation; Modulations/ReturnFan.mo accepts a
return-damper limit input. These are control-structure witnesses, not an AFDD classifier oracle.

The source establishes topology, comparisons and applicability. Unknown/error treatment,
ambiguous endpoint handling, missing-data windows and duration summaries below are OBA decisions.
The pinned Open-FDD classifier and clock-hour entry counts remain an explicitly different variant.

## Binding API

`classifyOperatingState(binding, {timestamps, columns})` returns one output per original
observation, or one structural input error. Canonical inputs are a Float64 timestamp slice
(UTC Unix seconds) and a named map of aligned Float64 column slices; null is encoded as NaN.
All column lengths must equal the timestamp length. A CSV adapter validates explicit UTC text
before conversion. Native callers validate finite, strictly increasing timestamps. Neither binding configuration nor column names are numeric rule params.
Derived coil/damper commands, endpoint values and command-source proof arrive in percent;
status-source proof is a scalar status convention. No magnitude-based unit inference occurs.

The JSON configuration has these fields:

- `contractVersion`: `g36-mzvav-state-1`.
- `mode`: `supplied` or `derived`.
- `fanProof`: `{ "source": "status", "column": "...", "threshold": number }` OR
  `{ "source": "command", "column": "...", "threshold": number }`. Source and threshold are
  mandatory; no default or automatic fallback exists. A bound null status is unknown even when
  an unrelated command column is on. A configured but absent column is a structural error.
  The existing status convention is expressed explicitly as threshold 0.05.
- Supplied mode: `stateColumn`, with no derived-mode fields. The supplied domain is exactly
  integers 1–5. Nonmembers, fractions, nonfinite values and missing cells are unknown.
- Derived mode: `topology`, `heatingCoil`, `coolingCoil`, `damperColumn`, and the endpoint
  required by that topology. No `stateColumn` is permitted.
- Each coil is `{ "installed": false }` or `{ "installed": true, "commandColumn": "..." }`.
  Only an explicitly absent coil substitutes zero. A present coil's missing command is unknown.
  Declaring a coil absent also requires the consuming rule selection to omit its associated tests;
  it does not magically make a coil-dependent fault condition applicable.
- `return_fan`: `damperColumn` binds return-air damper command; `maxReturnAirPosition` is required.
- `relief_separate_minimum`: `damperColumn` binds economizer outdoor-air damper command. No
  endpoint binding is needed: the classification endpoints are 0 and 100 percent.
- `relief_common`: `damperColumn` binds the common outdoor-air damper command;
  `minimumOutdoorAirPosition` is required.
- Endpoint binding is exactly `{ "constantPercent": number }` OR `{ "column": "..." }`.
  Constants are explicit site assertions, not defaults. Column values are current, unaveraged,
  timestamp-aligned observations. No fallback to a constant occurs after a missing column cell.

Supply fan speed is not needed to derive state, though FC1 independently requires it. Return or
relief fan commands are not inputs to the state tables. Fan equipment cannot be declared absent
for this AHU contract. Nonhydronic coil support needs a documented command mapping; absence of a
water-valve point alone never establishes an absent coil.

Configuration keys not applicable to the selected mode/topology are errors. Bound column names
must be nonempty strings. All configured columns must exist even when every fan observation is
off; validate structure before evaluating rows. Invalid constants, contradictory fields and
unknown modes/topologies are structural errors. Proof thresholds must be explicit finite numbers. Status-source thresholds may be any finite
number and status proof accepts any finite scalar, with no status-domain whitelist. Command-source
thresholds must be in[0,100]; command proof must also be in[0,100]. An out-of-range finite command
proof yields unknown/invalid_input, naming its column, before the threshold comparison.
Nonfinite/nonnumeric proof is unknown/run_proof_unknown. There is no automatic source fallback. Derived percent row values outside0–100 produce unknown/invalid_input. Missing, nonnumeric and
nonfinite cells normalize to missing before the typed-array API boundary; they produce unknown
evidence rather than clamping, rounding or an exception. Thus native f64/NaN inputs never need
to distinguish an original CSV text token from any other missing value.

## Row outputs and decision order

Every row output has `state` (integer 1–5 or null), `assessment`, `reason` and `input`
(the affected column name or null):

- `classified`, state 1–5, reason null;
- `equipment_off`, state null, reason `run_proof_false`;
- `unknown`, state null, with a reason from the list below.

Normalize missing/nonfinite proof to unknown. Otherwise running means selected proof > the explicit threshold. Equality is off.
A status threshold 0.05 expresses existing semantics; another threshold is an explicit binding choice. False proof yields equipment_off; unknown proof yields
`run_proof_unknown`, with input naming the proof column. Other classified/off/ambiguous rows
have input null. These precede command/state-cell checks, but not structural validation.

For a running row, validate all configured required cells before classification. Invalid command
or endpoint cells yield `invalid_input`; missing/nonfinite cells yield `missing_input`. Supplied
state nonmembers yield `invalid_state`. Return the lexicographically first affected column in the
`input` diagnostic to make multiple invalid inputs deterministic across languages.
Nonfinite and nonnumeric values count as missing, including literal NaN/Infinity CSV cells.
CSV adapters normalize these to the same null/NaN evidence before native classification. Raw
Boolean values are nonnumeric/missing too; Boolean timestamps are invalid_timestamp. Callers may
explicitly convert a site Boolean to0/1 before Float64 ingress; the classifier never infers this.
This rule does not change the legacy fault evaluator's finite() behavior. A finite
supplied state outside its exact domain remains invalid_state; a textual state normalizes to missing.

For derived classification, let H/C be heating/cooling commands and D the selected damper.
Define L/U as follows: return_fan uses MaxRA-P/0, relief_separate_minimum uses 0/100, and
relief_common uses MinOA-P/100. Strictly between means min(L,U)<D<max(L,U).

| State | Valve conditions | Damper condition |
|---|---|---|
| 1 | H>0 and C=0 | D=L |
| 2 | H=0 and C=0 | strictly between L and U |
| 3 | H=0 and C>0 | D=U |
| 4 | H=0 and C>0 | D=L |
| 5 | No normal state matches, with all required evidence valid | Any |

Use exact comparisons without hidden tolerance, smoothing, dwell or hysteresis. Evaluate the
normal-state matches as a set, not a priority chain. One match gives that state; zero gives state 5.
Multiple matches give `unknown/ambiguous_state`. Endpoint equality is not globally invalid: a
controller can legitimately reach an extreme. For example, MaxRA-P=0, D=0 and C>0 matches both
states 3/4. With the same endpoint and H>0,C=0,D=0, only state 1 matches and remains classifiable.

The binding produces the canonical `operating_state` input role plus row assessment diagnostics.
Rules still require separate run proof. Supplied mode is the default compatibility adapter for
existing role-named frames; do not reclassify or silently replace their states.

## Optional rule applicability stage

Card extension: `pipeline.operatingStateGate = { "role": "operating_state",
"allowedStates": [2,3,4] }`. Require a declared role with domain 1–5, a nonempty unique subset,
and agreement with `applicability.operatingStates`. This stage is optional and independent of
smoothing. Without it, state eligibility is unconditional and averaging introduces no
operating_state binding requirement. FC4 independently consumes supplied state in its predicate.

Independent measurement processing uses `pipeline.smoothing.windows`, an array of
`{role, secondsParameter}` records,
with unique roles and independently configurable windows. This shape selects the independent
measurement policy whether or not operatingStateGate exists. The legacy roles/secondsParameter
shape selects the unchanged 0.1 processing policy. A gate requires windows (possibly empty);
windows never require a gate. This avoids unnecessary state/valve/damper bindings for FC2/FC3,
whose applicability spans every state. A card cannot mix both smoothing shapes.

For independent-window cards, process fan proof and gaps, collect each valid measurement into
its own window, then apply optional state applicability and other predicate-input validity before
predicate/confirmation. When a gate exists, unsupported or unknown state suppresses predicate
output and clears confirmation; neither
creates a missing measurement. Missing nonsmoothed operands likewise preserve measurement windows.

A missing smoothed value creates a hole only in that role's held interval. Other roles continue.
A trailing average is known only if its full elapsed window has valid measurement coverage.
At timestamp t, a null CURRENT measurement can coexist with a known past-window diagnostic over
[t-W,t): required-current-input policy still makes raw/confirmed null. Its forward-held interval
[t,next) then becomes a coverage hole. Do not discard otherwise valid historical measurements.

For positive independent windows, preserve the original integral arithmetic on ordinary values.
Let scale be the maximum absolute finite measurement among intervals with positive overlap, and
let MAX=1.7976931348623157e308 (the largest finite IEEE-754 double). If scale is zero, return zero.
If scale <= (MAX/2)/W, use sum(value*overlap)/W in chronological interval order. This conservative
absolute-integral bound preserves existing finite-value rounding while avoiding an unsafe area
product. Otherwise use scale*clamp(sum((value/scale)*(overlap/W)), -1, 1), again in chronological
order. Normalize both the value and overlap before multiplication in this fallback. A zero window
still uses the current measurement and bypasses averaging arithmetic entirely.

Complete held-time coverage is checked independently before either arithmetic branch. Current
zero-duration values do not contribute to scale. The fallback clamp corrects only dimensionless
roundoff: a convex mean of values normalized by max absolute magnitude lies within[-1,1] in exact
arithmetic. It is not a physical sensor bound or a tolerance added to predicate comparisons.
For a constant1e308 held over60s, the known mean stays1e308 instead of forming an infinite1e308*60
intermediate. The max-finite constant100s example also avoids a rounded normalized sum slightly
above1 overflowing on rescale. This policy applies only to independent windows, not legacy shapes.

Fan-off/unknown proof and oversized gaps retain existing reset behavior. Diagnostic state changes
do not restart fan startup holdoff. Mode-change suppression retains complete measurement history
as in 0.1.0. Commissioning never bypasses state applicability, missing inputs or window coverage.
Reset predicate-specific accumulators on unknown/unsupported state; this is an OBA choice separate
from continuous measurement averages. No later operator may inherit an unstated freeze policy.

## Gated duration and summary policy

On eligible held intervals, fan false/unknown contributes no active, covered or fault time.
Proven running with a valid unsupported state contributes none. Proven running with an unknown
state contributes active time but no coverage/fault time. Supported running time contributes
active time; covered/fault durations follow the existing three-valued output contract.
Thus known exclusions cannot cause an artificial coverage failure, while missing state cannot
improve coverage. The meaning of activeSeconds changes only on explicitly gated cards.

Keep zero-duration last rows and original oversized-gap exclusion. Virtual timer events copy the
same normalized state/evidence and cannot rehabilitate an invalid original observation.
Legacy-shape cards retain legacy summary precedence. Independent windows without a gate use
that same precedence, with unconditional state eligibility and no state-column requirement.
For independent windows with a state gate:

1. No rows: not_assessed/no_data.
2. Every original proof known false: not_applicable/equipment_off.
3. At least one positive-duration running interval exists, every such interval has a known
   unsupported state, and no positive-duration unknown-proof interval exists:
   not_applicable/operating_state_not_applicable, all durations zero.
4. No active elapsed interval: not_assessed/no_active_time.
5. No covered elapsed interval: not_assessed/no_coverage.
6. Coverage below floor: not_assessed/insufficient_coverage; faultSeconds 0, series preserved.
7. Positive faultSeconds: fault/null; otherwise pass/null.

Do not let an unknown-fan interval disappear into the all-unsupported summary. Known off intervals
may accompany known unsupported intervals without introducing uncertainty. Unknown state while
running prevents the all-unsupported shortcut and reduces coverage. Unknown values only in a
zero-duration final row do not manufacture an unknown elapsed interval. A single unsupported row
has no elapsed applicability evidence and yields no_active_time.

## Fixture format and version strategy

Classifier corpus: `classifiers/g36-mzvav/vectors/<case>/case.json`, `input.csv`,
`expected.json`. Case metadata includes binding, category, sources and original hand derivation.
Expected JSON is either row outputs or `{ "error": { "code": "...", "path": "..." } }`.
Structural codes are `invalid_configuration`, `missing_column`, `invalid_timestamp`,
and `invalid_input_shape` (a typed input column length differs from timestamps).
If mode/topology/installed discriminators are invalid, suppress only dependent branch errors,
while still validating common and independent fields. Unknown mode does not invent errors for
otherwise known derived fields; unknown topology does not invent incompatible-endpoint errors.
A coil with installed:null reports its installed field, not its still-provisional commandColumn.
An endpoint with two sources or any extra key reports its parent pointer as one invalid union.
Independent errors can still sort before a bad discriminator (fanProof.column precedes mode).
For configuration, missing-column and shape violations, return the lexicographically first
JSON Pointer within the current validation category. Timestamp violations instead select the
earliest offending ORIGINAL ROW INDEX numerically: row2 precedes row10. Escape column names
in JSON Pointers by replacing ~ with ~0 and / with ~1, in that order. Validate
binding configuration, then column presence, then aligned lengths, then timestamps before evaluating
any row. An error returns no partial row outputs.
Human-readable messages are not comparison oracles. Error paths use JSON Pointer for binding
errors and `/columns/<name>` for missing bound columns. CSV/timestamp-slice errors use `/rows/<index>`. Shape errors name `/columns/<name>`;
these need native utility argument tests because a rectangular CSV cannot express unequal slices.
Rows share the existing strict UTC, increasing-time input contract. Input CSV may contain blank,
NaN and Infinity cells; expected JSON uses null, never nonstandard JSON numeric tokens.

Classifier fixtures test bindings independently of rules. Existing rule vectors remain canonical
supplied-state inputs; classifier results must never generate their expected fault outputs.
A separate stage corpus exercises window/summary behavior without inventing catalog cards. Initial fixture values are literal hand derivations, written before native code exists.

Specification0.2.0 freezes this additive opt-in contract. Existing three cards receive metadata-only
specVersion/revision increments; their logic, parameters and71 behavioral expectations remain
unchanged. Their legacy smoothing shape keeps its existing behavior. Reports must be regenerated
after source integration.
Do not introduce a multi-version loader or label this0.2 contract as a frozen1.0 specification.
