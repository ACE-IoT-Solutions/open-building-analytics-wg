# Nonlive AIRCx condition/output proposal

This isolated layer preserves source c40b62, selections85b6, operational ea926 and
Root peer47f3 without modifying them. It proposes stable authoring/API names before
whole-condition oracles. It is not a live schema, card, runtime or numerical AST.
The existing121 hand controls remain abstract primitive/state witnesses.

## Entrypoint and scope

`evaluate_condition(condition_id, frame, *, aircx_binding, parameters=None)` selects
one of17 immutable conditions in `conditions/`. It creates one new run per batch.
No per-row reset/new-run flag or mutable configuration exists. A binding identifies
`oba-aircx-pnnl27338-corrected-v1`, its group, the exact equipment ID, reporting IANA
timezone, intended sample period, fixed ordered cohorts, proof choice and provenance.
Unknown fields, condition/group mismatch, unknown units, invalid static values or
cohort identities reject the entire call before input. Unknown input cells are
row evidence, not missing configuration. Parameter keys are condition/profile-owned;
source-evidence metadata is read-only and cannot override inputs or thresholds.

All parent coupling remains: airside requires SAT, pressure, zone damper/reheat and
resolved fan proof; economizer requires its full current parent and BOTH parallel
sensor collectors/latches; HW requires boiler proof and DP/supply/return/pump cohorts.
HW OAT is required only for high-loop-pressure's DP bank. Unselected leaves need
not emit verdicts. Optional target absence never suppresses an ordinary detector.
Temperature-only leaf naming does not permit dropping its unrelated parent inputs.

Stable condition IDs are `aircx.air.*`, `aircx.econ.*` and `aircx.hw.*`; group IDs are
`airside`, `economizer` and `hot-water`. These are proposed names, not registrations.
A future live metadata branch must be separately reviewed; `pipeline.profile` stays
reserved for the existing faithful Source profile. No live version change is made.

## Ordered qualified input

Each cohort has a nonempty stable `cohortId` and ordered `members` list. Each member
has exact `memberId`, owning `equipmentId`, source `column` and original provenance.
Member IDs are unique within a cohort; cohort IDs are unique in the binding.
Order is the authored list order, never lexicographic sorting or observed availability.
All configured mean members, including zero pump commands, participate. Missing one
member makes that mean unavailable; no point/zone/pump is dropped. Cross-cohort
physical relationships are explicitly commissioned, not inferred from column names.
No exact ontology/port equivalence is asserted by these authoring names.

Temperature inputs are°C, pressure Pa, commands/speeds%, statuses numeric0/1.
All source-wire conversions occur per member BEFORE current cohort aggregation.
The cohort's semantic field fixes its source wire unit:°F, inH2O or psi. A caller
cannot switch the profile to source-unit inputs. Commands/speeds must be0..100;
status aggregation is any known1→ON, all known0→OFF, otherwiseUNKNOWN. A bound
status cohort's invalid cell never activates speed fallback. Speed proof must be
selected statically, with a complete speed cohort and mean>20%; boiler proof has
no speed alternative. No physical values are manufactured from another cohort.

The reserved identity column is bound explicitly; every original label must equal
the declared equipment ID. No numeric coercion, aliases or per-row equipment switch.
All bound columns must exist, even if every current value is null. Typed text,
Boolean/nonfinite/null numeric cells are unknown; an explicit ASCII CSV parser may
parse valid numeric lexemes before this boundary. Unknown extra columns can be
retained but never substituted for a required member.

## Clock and collection

Initial clock transport is ISO UTC text or decimal INTEGER microsecond strings;
no Float64 epoch API is proposed here. Reject nonzero sub-microsecond digits,
ambiguous/non-UTC offsets, duplicates and nonincreasing instants before input.
UTC bounds and intervals serialize as canonical decimal integer strings, avoiding
JSON integer rounding. IANA local-date conversion is explicit and validated.
Intended sample period is positive and≤300s.
Observed irregular links≤300s are equally weighted, never interpolated/held.
Gaps>300s have the reviewed abort/freshness effects before destination processing.

Air ordinary:900s warmup,900s window/count≥10, inspect OLD bank before current
append. HW ordinary:7200s/count≥20, append current BEFORE readiness checks.
Economizer:1800s window, candidate span<3600s, mixing count≥20, others≥10; short
count retains until the strict maximum. Fully-open sensor branch starts atD>90,
waits≥300s, then needs>20 poststabilization rows. Sensor failure latches persist
through missing/off/gap/closed-damper; only the matching qualifying pass or new
run clears them. Positive qualifications expire only at observed age>3600s.

Daily outcomes close on an observed new local date before current quality checks.
A valid complete prior date begins at its local midnight, has no relevant unknown
or>300s gap and closes via an adjacent≤300s next-date observation. EOF NEVER
closes a date. Repeated DST hours retain their UTC offsets and distinct samples;
missing local hours are unobserved, not zero. Explicit weekly schedules use
half-open occupied intervals; equal00:00 bounds mean no occupied interval.

## Output envelope and ordering

Exactly these top keys are proposed: `profileId`, `conditionId`, `groupId`,
`equipmentId`, `inputCount`, `completedRecords`, `observationEligibility`,
`pendingState`, `abortedBanks`, `parameterEvidence`. There is no `raw`, `confirmed`,
physical fault-duration summary, retuning command, energy estimate or inferred
system-healthy verdict. A selected-condition pass is only that completed test.

`completedRecords` contains ONLY ready ordinary-window or observed closed-date
records. Each has collector ID, kind, bounds, closure tick, sample count, span,
status/reason, source-unit-qualified metrics, named components and companions.
Ordinary bounds are actual first/last accepted samples; daily bounds retain
all observed samples and expose eligible/excluded/unknown counts separately in
source-qualified metrics. Closure tick can be later for OLD bank/date closure. Record order is numeric closure time, then fixed collector
order (mixing before fully-open for the sensor condition). At a boundary, prior
date closure precedes gap/current processing. No sort uses lexical timestamp text.

A daily record includes local date, timezone and exact local-midnight UTC bounds,
plus observed first/last sample ticks; never force23/25-hour DST dates to86400s.
Window span is last-first, not a duration claimed covered or faulty. Counts are
actual rows, never scheduled/filled rows. A completed insufficient-count/max-span
record is not_assessed with retained counts/metrics, not false.

`observationEligibility` aligns one record to every original valid timestamp. It
keeps current global eligibility/reason separate from sensor qualification, both
failure latches and positive timestamps. Expiry/off/gap cannot hide a known latch.
Daily tri-state is separate: HW knownOFF excludes before missing other sensors;
knownON needs ALL global means known before testing the strict operating envelope.
Air knownOFF still needs complete parent evidence for daily observations.

`abortedBanks` records only NONEMPTY interrupted banks with original bounds/count,
interrupting observed tick and exact reason; these are never completed results.
`pendingState` is an EOF snapshot of remaining banks/date collection, not an event
or verdict. An unclosed final date has incomplete_day here, including when its
observed range looks suspicious. Empty input has inputCount0 and empty output
arrays; validated configuration does not fabricate a no-data condition result.

Components use known_true, known_false, unavailable or not_evaluated. Metrics use
available, unavailable or not_evaluated.
Skipped arithmetic is not measured0 or a missing sensor. Companions preserve
tracking, independent excess-intake flags and unoccupied pressure inconsistency.
For excess intake, reliable-Q damper/fraction flags remain separate; proposed
primary status is fault if either flag is true. For unoccupied operation, a
primary run-percentage pass may coexist with a separate pressure-inconsistency
companion; it must never be described as equipment health.

## Exact arithmetic and boundary authoring

Use the reviewed two-operation F=(C*r)+32, r=roundedBinary64(9/5), source difference
K*r, and division by249.08891/6894.757293168. Ordered member sum starts+0, then one
count division. Temporal sums follow chronological row order. Paired differences,
absolute differences and thermal ratios are computed per aligned row FIRST.
No compensation, FMA, reassociation, clamp or late cancellation rescue.

`parameterEvidence` records every effective canonicalSI value, nominal published
source value, effective source-wire value/units and wire hex. It is output evidence,
not an override channel. Full boundaries begin at authored canonical input bits,
then justify each conversion and aggregation; a post-parent decimal assertion is
not a whole-condition oracle. Left-to-right branch-local arithmetic remains explicit.

Two feasibility limits need honest coverage: defaultHW7200s plus gap≤300s implies
at least25 rows, so the abstract count20 equality cannot be a full default window.
Low-SAT fraction25% equality with bounded0..100 reheat implies mean≤32.5, so its
other conjunct mean>50 cannot hold. Named components preserve that atomic evidence;
no illegal full-parent inputs are invented to make an unreachable final boundary.

## Requested review before large authoring

Daily primary reason order is data_gap, incomplete_day, missing_evidence,
no_eligible_data, insufficient_count; preserve all quality issues and observed
counts/ranges regardless of the primary reason. EOF stays pending incomplete_day.

Approve exact output/collector/reason keys, optional-target representation,
per-condition full-parent binding and component states. The standalone JSON schemas
are proposals only; semantic finite/identity/order/calendar checks accompany them.
Once frozen, author all7S5 kinds per17 conditions, each required member/role hole,
nonzero timing/reset/gap, calendar/DST/EOF and persistent sensor-latch cases by
literal/RLE hand derivation. No candidate evaluator or APAR kernel will author or
supply expected values. Authoring can expand fixed literals/clocks, not calculate
new FDD expectations. Independent review precedes any live metadata or native work.

## Additional proposal details

Schedule arrays are ordered nonoverlapping local-minute intervals. Overnight
occupancy is explicitly split; only00:00/00:00 is the empty shorthand, not24hours.
Date exceptions replace the weekly day's entire list. Both repeated DST local
hours use the same schedule relation but retain separate offset-labelled samples.
Hourly observations are non-verdict companion data on the unoccupied daily record,
with UTC-sorted local-hour/offset buckets; a zero unoccupied denominator is null
and unobserved. No hourly fault or assumed24-hour day is invented.

Within a cohort, duplicate IDs or source columns reject configuration. Separate
cohorts retain their explicit identities; schema names cannot establish actual
physical qualification or invent missing members. A bound column absent from the
frame is structural refusal even when present-null cells would be skipped on a
known boilerOFF row. No equipment label is coerced before exact identity validation.

Known component results have null reason; unattempted comparison/arithmetic uses
not_evaluated/short_circuit, not measured0. Unavailable required arithmetic remains
arithmetic_unavailable. Every component/metric/companion ID and order is fixed by
the selected condition/collector registry; extra/missing/misordered entries reject
output validation. Generic schema dictionaries are shape mechanisms, not a numeric
AST or permission to register arbitrary expressions.

Full expected files may be literal envelopes or the proposed rle-observations
format. The latter repeats authored literal state objects and copies input clock
identity by original row index only. All verdicts, means, bounds, counts, flags and
closure ticks remain independently authored literals; expansion cannot calculate
any FDD expectation. Refusal expectations compare stable code/path only, not
implementation-specific prose. The17 condition records and these schemas remain
proposals until Root approves the complete checkpoint.

## Proposed parameter scope

`parameter-contract.json` lists proposed canonical names, source defaults/units,
inverse default definitions and domains. Each condition lists only its functional
parameters and binding-conditional controls. The300s gap,900s air startup,3600s positive sensor freshness and three codec constants
remain fixed policy; source parameters are not hidden evidence overrides. Parent
window/count defaults remain900s/10 air and7200s/20HW. Daily collectors have no
ordinary-window knob. All econ conditions retain the mandatory sensor parameters.
Source default values in seconds may be physically equivalent to report minutes;
exact report locators and nominal units remain in the source freeze. Effective
canonical/wire numeric defaults and hex witnesses are still to be authored before
large whole-case projections; no candidate routine resolves them in this checkpoint.

Duration parameters are proposed as finite binary64 seconds. Compare exact
integer elapsed microticks to their exact binary64 rational values; do not round
thresholds to a clock quantum or subtract epoch floats. The default timers are
integral seconds. Count controls are finite integral scalars; large finite values
simply cannot be reached on bounded histories. No empirical production cap is
claimed. Static conversion overflow and unordered effective envelope bounds refuse
configuration rather than becoming missing runtime evidence.

## Bounded input and schema status

The proposed public batch input is an explicit `columns` list plus `rows` in
`schemas/input.schema.json`. Each row has a `values` mapping with exactly that
column set and exactly one `timestampUtc` or `epochMicroseconds` clock field.
Numeric/text/Boolean/null cell identity is retained until the typed boundary;
unknown extra columns remain inert. The identity column remains a string and is
checked before numeric cell interpretation. Missing declared columns or row-key
shape mismatches are structural errors; present null measurements remain evidence
holes. Empty input may still declare all required columns and returns no records.
No dataframe date conversion or floating epoch transport is part of this proposal.

Case files add hand-derived basis and optional literal-input RLE. RLE expansion
may copy authored values and advance exact integer clock steps only; it cannot
calculate expected state, eligibility, metrics or verdicts. Case and binding
condition IDs must match exactly. Groups have no implicit global all-leaf output.

Only the selected condition's explicit parameter keys are allowed. The proposed
`parameters.schema.json` encodes finite binary64 machine bounds, positive timers,
integral sample counts and physical command/fraction domains. Binding-conditional
keys remain invalid unless their named target/proof/method is actually selected.
Effective temperature/pressure envelope ordering is checked after the stated
conversion, as are static conversion representability and resolved duration order.
These machine bounds are API representation limits, not PNNL recommendations.
The 55 adjustable definitions preserve source nominal values/units and pinned
section/figure locators; default-conversion formulas are explicit. Their final
canonical/wire hexadecimal witnesses precede whole-condition boundary authoring.

The fixed version-one900s startup,300s maximum observed link,3600s qualification
freshness, calendar rules and Boolean/collector evaluation order reject override
attempts. Parent durations/sample counts, source thresholds, open stabilization
and maximum analysis span remain explicitly adjustable. A5700s HW window with20
samples is an intentional override, never the default7200s case. The low-SAT25%
atomic comparison is retained as a named component rather than an impossible
whole-run conjunct-isolation claim.

This checkpoint contains schemas, condition contracts and structural controls only.
It proposes no live schema migration and has zero full-condition expected arrays,
zero kernels and no numerical assessment. The 121 reviewed abstract controls are
unchanged. Review this bounded proposal before authoring the large hand corpus.

The schema smoke controls exercise structural branches, primitive type domains and
immutable source pins. They do not implement the separately documented semantic
checks for commissioned physical qualification, calendar validity, exact table
key sets, binding-conditional override eligibility, effective numeric conversion,
collector/component ordering or completed-window readiness. Shape-only empty
objects in the checker are not claimed full numerical API output examples.
Metric entries with unavailable/not_evaluated contain no numeric value; only an
available entry may expose an actually computed numeric source metric. Component
states explain skipped branches without fabricating measurements. Sample count
bounds at2^53−1 preserve exact JSON count transport, not a production data cap;
microtick coordinates and durations remain decimal strings.
