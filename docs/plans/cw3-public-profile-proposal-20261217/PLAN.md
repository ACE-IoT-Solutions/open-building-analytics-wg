# CW3 public aggregate profile proposal

Proposal only. This checkpoint itself changes no card, schema, role, native code, authority,
expected science result or capability; already authorized plan work continues. The existing three private
kernels and every original hand/source/probe epoch remain immutable. This advances
C3/M4 after its C2/F5/M1 prerequisites; it does not replace their acceptance gates.
The present35 represented Open-FDD cards still leave54 missing identities. Registering
these three later would mean38/51, not three additional qualified sample rules.

## Identity, output and availability

Propose three distinct cards `openfdd.cw-apr-1`, `openfdd.cw-fan-1` and
`openfdd.cw-opt-1`, under one new named profile
`openfdd-condenser-water-postgres-16b34032-v1`. Proposed output contract:
`oba-openfdd-cw-aggregate-v1`; transport `oba-openfdd-cw-json-v1`. These strings are
reserved here for review, not registered or shipped. No existing CHW/OA/six-rule
profile, selector, manifest or expected source is widened.

Both per-equipment bound series and full grouped source histories return
aggregate-only Level1. A history response is `{profileId, ruleId, groups}`; each
group has nonblank external `equipmentId`, independent nullable/text
`sourceEquipmentId` and exactly the five source fields `equipment_id`,
`fault_hours`, `covered_hours`, `active_hours`, `fault_pct`. Numeric fields are
original PostgreSQL decimal strings or NULL, never JS/R/Python float rewrites.
A bound response has the same identities and `aggregate` object or NULL when the
source SELECT returns no row. An empty batch has groups[], preserving the distinction.
There is no sample fault array, inferred three-state result, state machine, control
instruction, live actuation, energy measurement or synthetic source health label.

Source SELECT group order is unspecified. Public histories sort NULL source key
first and then exact Unicode scalar strings consistently across languages, without
normalization; complete keyed results must be preserved. NULL, empty, literal
"null", whitespace and ordinary source keys remain distinct. An external hardware
identity is separately qualified/nonblank. All groups succeed atomically or the
whole response is one refusal without partial aggregates.

All six global teaching implementations remain NIM/null. Initial profile records
also remain NIM/null in all six languages. The schema should permit exact reviewed
Python/Rust implemented entrypoints from the outset, while actual records stay
unavailable until physical artifact qualification. SQL/R/Axon/CDL stay profile NIM
unless independently implemented/qualified later. Expressibility is distinct from
availability; do not mark a language impossible merely because this interface is
unimplemented. Review status and capability status remain separate.

Proposed dedicated APIs are Python `condenser_water.evaluate_exact(rule_id, raw)`
and Rust `condenser_water::evaluate_raw(rule_id, raw)`. There is no caller root,
descriptor, registry override or embedded executable logic. A native profile gate
validates all three physical card/registry/manifest/authority resources first;
then exact selected CW identity, then payload. Invalid selector plus poison must
still return profile_unavailable when the fixed physical profile is unavailable.
Successful gates never admit other Open-FDD identities. Public production signatures
and error contracts need review before moving the Rust cfg(test) fence.

## Existing source and private evidence

The sole source revision is `16b34032255f76fc4ff527c094c1b63f6f7085bd`, with14
original MIT witnesses. The original68 hand cases were frozen before rendering or
SQL execution. Their raw original query outputs retain NUMERIC text/SQLSTATE and
full keyed groups. The original seven kinds are present for every identity:
fault, healthy, boundary, missing, gate_off, gap, irregular. They are source cases,
not yet literal public-wire vectors or installed-package qualification.

Later epochs add four APR fan/lazy-overflow original queries and one valid scalar
Unicode-key query. Separate typed scalar controls retain Python's first4fail/2pass
and later correction. Do not combine these into a fictional first73 probe, infer
new hand arithmetic from a candidate or relabel the typed6 as six PostgreSQL cases.
The machine witness pins original68 and later archive/member locators separately.

APR compares `(water−wetBulb)>approach_max` after the fan>=0.5 branch. FAN compares
`water>((wetBulb+cw_approach)+excess_beyond_approach)` with the same fan branch.
OPT compares `water<((wetBulb+cw_approach)−cw_slack)` without a fan requirement.
Preserve binary64 operation order. Strict-temperature equality is false. The fan
quantity is numeric screening evidence, not a full-speed statement or percent
threshold. Four later source observations establish lazy APR overflow behavior
on the pinned PostgreSQL backend; do not claim universal SQL AND evaluation order.

APR/FAN have no startup. OPT uses600seconds/poll ceiling rows, not CHW1's900seconds;
its consecutive physical-on rows include the current row and do not become an
elapsed-gap startup model. Proof selects first non-NULL pump status>0.05, chiller
status>0.05, flow>0.0630902L/s or chilled-water pump command>0.5. Known off blocks
lower priorities. APR/FAN do not suppress merely absent physical proof. OPT uses
resolved operating status as its startup fallback. The separately selected resolved
gate and group-level absent-proof override retain their distinct source branches.
NULL source-key correlation retains the original SQL quirk.

All three use eligible forward holds through3600seconds, omit longer holds, reset
confirmation after a long gap and give the last observation zero. Confirmation
includes current held time. At ordinary300second cadence six rows cover1500seconds;
with default900second confirmation fault examples APR/FAN have900fault seconds,
OPT600. These facts do not establish public clock-range/JSON/CSV/error priority.

## Explicit request, physical bindings and units

Like reviewed CHW, propose closed requests with `profileId`, `ruleId`, `adapter`,
`units`, `parameterization` and either `binding/timestampUtc/columns` or
`bindings/rows`. `source-history-v1` accepts interleaving and arbitrary unique-clock
order, groups each nullable source identity and sorts independently. Each source
key requires exactly one explicit physical qualification; missing or duplicate
qualification refuses. `bound-series-v1` accepts one commissioned boundary with
strictly increasing clocks. Do not drop anonymous groups, conflate key types or
restrict a valid multi-equipment source history to simplify implementation.

Keep eight exact source role keys in both adapters. APR/FAN require the water,
wet-bulb and fan-command bindings; OPT requires the two temperatures. Optional
proof bindings may explicitly be unbound, but then every cell must be NULL.
Present-but-NULL versus absent/unbound roles stay explicit. Finite numeric source
cells or NULL only: no Boolean, text, object, array, private-number marker,
NaN/Infinity, inferred status or magnitude-based command conversion.

The water station is an explicitly qualified condenser-water analysis station,
not an inferred tower/chiller port. The representative weather-service wet bulb
is separate external context with source/station/exposure/cadence provenance, not
an invented tower-mounted sensor or substituted dry bulb. No unrequested as-of
weather merge is imported: literal SQL uses the provided row's wet-bulb cell.
Every physical proof must identify its originating equipment and relation to this
analysis boundary. The source key chilled_water_pump_command stays exactly that;
it must not be silently renamed to a condenser-water pump.

Propose eight local numeric screening roles, listed in roles-proposal.json. The
new condenser-water names avoid existing upstream Boolean/numeric collisions and
CHW-specific scope claims. Register none yet. All ontology mappings remain
unasserted unless independently justified; no s223BinaryOnOff mapping for numeric
0.05/0.5 proof. Reuse existing roles only after checking exact quantity, units,
value kind and physical scope, not merely spelling. Original source keys never change.

`source-units-v1` retains DEG_C, L/s and numeric dimensionless evidence unchanged.
`canonical-si-v1` declares absolute K for each temperature, m3/s for flow, and1 for
numeric evidence. Convert each K cell by one ordered binary64 subtraction273.15
and each flow by one multiplication1000 before the source fold; temperatures are
not pre-subtracted. No implicit percent conversion, Boolean coercion, universal
round-trip, differential-temperature cancellation or changed threshold units.
Freeze independent bit/rational conversion and overflow/underflow controls before
execution. Keep original73 source-unit oracle bodies unchanged. Parameters remain
in the separately named source-tuner-v1 adapter initially; a later SI parameter
adapter needs its own documented operation order and independent controls.

## Raw JSON, CSV and diagnostic precedence

Strict JSON preserves original numeric lexemes (including−0 and underflow) and
object member order for source tuner semantics. Reject decoded duplicate keys at
every depth, malformed UTF8/JSON, named NaN/Infinity, literal/escaped lone
surrogates and more than96 open containers, counting root1 and ignoring quoted
braces/escapes. Scalar Unicode pairs decode to their original scalar. Do not add
a global finite-number check that wrongly rejects a valid finite-syntax huge
legacy alias discarded when the new tuner is present.

Clock transport uses declared exact UTC microseconds, with no float epoch or
POSIXct inference. Propose the existing reviewed UTC Gregorian wire grammar,
including explicit zero-only precision beyond6 digits, no leap-second/offset
reinterpretation and unique clocks per source key. Verify source-domain range and
full interval arithmetic before reusing the shared parser. Duplicate-clock
upstream ambiguity is explicitly excluded, not given an invented golden. Bound
clocks are strictly increasing; histories preserve source grouping/sorting.

Predeclare priority: fixed physical profile availability, exact selector, raw
transport/strict decode, closed request identity/adapter/units, physical bindings,
then original-order per-row shape/source identity/clocks/column kinds, ordered tuner adapter,
SI conversion, then source arithmetic. Within data admission preserve row/role
order and original paths. The tuner adapter separately preserves original
alias/new-name precedence and retired/unknown/multi-error order. Public diagnostic
codes/paths must be independently frozen before implementation; original renderer
ValueError or PostgreSQL prose is not copied into an invented native ABI.

Only demonstrated source float8 overflow paths normalize to source_execution_error
with22003 and unchanged selected identity. Unsupported codec/invariant errors
must remain explicit internal failures, not fabricated source22003/22012. Error
responses retain full profile/rule envelope and no partial group data. Legacy
private messages/outputs remain historical and separate from public normalization.

Propose default CLI `condenser-water` raw-file mode: fixed native gate and selector
before opening/reading any path, full original UTF8 bytes to the public API, exactly
one full response+newline and declared exit code. CSV ingress must keep the full
history-group domain, not silently only bound data. Use a separately strict mapping
object with exact profile/rule/adapter/units/physical qualifications and column names;
reject decoded duplicate mapping members recursively before opening CSV. A source-key
column carries a strict JSON string-or-NULL token to preserve NULL/empty/literal-null
and arbitrary Unicode identities without an ambiguous CSV null sentinel. A bound
CSV uses its explicit mapping binding. Timestamp cells remain exact text; numeric
cells retain strict original JSON-number tokens or explicit NULL tokens. CSV quoting
is decoded once; no numeric coercion, locale guess, control inference or detector math
in ingress. Review this explicit encoding before implementation; prove full-body
JSON/CSV equivalence with independently frozen cases and malformed preaccess controls.

## Authority, schema migration and installed proof sequence

First Root reviews this proposal and machine witnesses; no public evaluator or
card/science mutation precedes that review. Then freeze public admission/clock/
CSV/SI controls independently and author literal public request/expected projection
recipes. Each projected original case must link exact hand and raw source body;
new physical identities require an explicit separate binding ledger. Full source
histories, NULL quirks, exact numeric strings and source-error cases stay visible.
No source oracle rerun is needed merely to repackage unchanged observations.

Propose an additive0.7 schema/roles migration from current0.6, pending exact policy
review. Preserve every old v1/canonical branch and historical byte witness; use
explicit new aggregate output/profile/pipeline branches with bidirectional identity
constraints. Runtime schemas are closed and reject cross-contract fields. Semantic
validators enforce exact73 source-case IDs and unique(ruleId,caseId), exact7-kind
coverage per rule, full reference freshness and slug-specific hand/source attribution.
The typed six-key controls stay separately labelled; new admission/SI/CSV cases
need their own frozen namespace/counts, not synthetic73 source credit.

Actual shared-consumer inspection corrects the initial broad coupling assumption.
OA1251 directly pins none of root VERSION/compatibility/schema/oba-roles/full
registry. CHW933 directly pins exactly VERSION, compatibility.json, oba-roles and
root rule-card.schema. Each profile separately lists its own card, membership and
full registry as three mutable qualification files. Both P/R native gates check
the exact named registry reference, not a whole-registry hash. Do not force an OA
recut for untouched immutable/code inputs merely because a new profile is added.

Changes to CHW's four direct shared members require a new honest index/contract
recut and changed-consumer proof. Complete registry bytes are coupled separately
by exact fixture/preparation/normal-producer postimage ledgers and Rust package
inventory. Preserve all old preimages/receipts/SDKs. Historical inverse projection
may restore only exact reviewed whole known postimages to exact old bytes; unknown
edits must remain rejected. Never broaden schema peeling, restamp a report or
claim old packages qualify new source. The independently copied Root receipt
records these distinctions. No live migration/report refresh is performed here.

The future closed authority must enumerate three actual cards, original notes and
figures, profile/diagnostic/request/response/binding/parameter/case schemas, canonical
role records plus original role book, registry/tuners/runtime/source renderer and
its complete transitive import closure, all literal source/hand/case pairs and all
native source utilities consumed by each target. Packaging resources must include
that complete closure: Python normal importable helpers separately from bundle
resources; Rust actual extracted source/build files and explicit bundled authority.
Do not call a dependency closed because the parent source file or old CHW bundle
was pinned. The witness records prerequisites, not a final authority member count.

Default production remains unavailable during authoring. Source-only facade/unit
hooks are not installed proof. Qualify an ordinary physical fixture by explicit
normative metadata postimages (three cards, registry profile and closed manifest;
generated mirrors/inventories separately), without modifying science/oracles.
Actual Python3.13 sdist→wheel/noneditable and Rust1.85 crate→external consumer/CLI
must exercise default gate/root selection, not caller roots/test hooks. Missing
installed bundle under a checkout must not borrow ancestor resources. Preserve
NIM/malformed/stale/missing authority actual artifacts or honest build refusals,
poison preaccess counts, source/package/used-binary custody and every first failure.

After those pass, normal profile producer/report/digest/matrix gets a disjoint
CW3 Level1 namespace with actual complete-body/schema captures. All6 global cells
and other4 profile cells stay NIM. Portal initially exposes literal examples and
an original physical/context/logic/worked-example page; a later WASM aggregate
workspace needs its own availability/UTF8/owner/window/export/lifecycle/accessibility
proof. No existing full-source/sample/performance gate is waived. Original5ms/16.7ms
budgets are not claimed and need separately approved independent cohorts/quiet runs.

## Checkpoint limitations

The witness checks14 source blobs directly against pinned Git, all68 hand/original
observation pins, both unchanged private proof archives against their member ledgers,
the separate five later original-control locators, seven private files against
current Root and the actual schema/role/profile precedents. It performs no fold,
source SELECT, pandas import, expectation generation or new scientific comparison.
An initial metadata-reader typo named nonexistent spec/evaluation-profiles.json;
its first FileNotFoundError is preserved. The corrected reader first verified the
complete explicit path list, then used the actual registry.json; no original
source/hand/expected bytes were changed. Scoped Ruff/format checks pass.
