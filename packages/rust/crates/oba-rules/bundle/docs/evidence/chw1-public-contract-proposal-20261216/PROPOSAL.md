# CHW-1 public aggregate proposal — unregistered and unavailable

Source checkpoint `41a3a9fc`; private candidate source `17b169a1`. This is a
reviewable proposal, not a public schema/card/profile registration or admission.
All six global and profile capabilities remain unavailable; public evaluator
exports, production fence changes, packages, browser and report refresh are held.
The 67 original source observations/private comparison remain immutable.

## Scope and interfaces

Propose exact rule `openfdd.chw-1`, profile
`openfdd-chw-low-dt-postgres-16b34032-v1`, aggregate contract
`oba-openfdd-chw-low-dt-aggregate-v1`, named Python
`chilled_water.evaluate_exact(rule_id, raw)` and Rust
`chilled_water::evaluate_raw(rule_id, raw)`. Named APIs select only this profile;
payload profileId/ruleId are required consistency assertions, never dispatch hints.
Python accepts str or UTF8 bytes and returns the complete envelope dict, raising
ChilledWaterError on refusal. Rust accepts (&str, &[u8]) and returns
Result<serde_json::Value, ChilledWaterError>. Error serialization fixes profile/rule
context independently of untrusted payload. No public fixture-descriptor argument
exists. Caller bytes remain unmodified; a CLI/worker owns exact request/export
bytes separately from the returned scientific envelope.
Do not reuse the fixed-six selector or widen its scope. Source identity may be
NULL/empty/whitespace; physical equipment identity is a separate qualified string.

Two explicit request adapters are required:

- `source-history-v1`: full source rows, arbitrary interleaving/order, explicit
  physical bindings per nullable/text source equipment key. Sort unique clocks
  within each key and evaluate all keys independently. Equal clocks across keys
  are valid; duplicate clocks within a key refuse. Whole-batch errors are atomic.
- `bound-series-v1`: one explicit physical binding plus source identity, exact
  timestamp vector and nine equal-length source-column arrays. Clocks must be
  unique/increasing as supplied. Never silently sort this facade. Empty input
  returns aggregateNULL; source-history empty input returns groups[].

Every source key present in history requires exactly one binding. Duplicate binding
keys refuse even if unused. Valid unused bindings are allowed but create no group.
The same hardware may be deliberately declared for two distinct source keys; they
remain independently evaluated partitions and never silently merge. Each output
entry includes both equipmentId and sourceEquipmentId, preserving disambiguation.
All bindings are validated, including unused ones; original empty-source output
still remains empty. NULL key does not acquire a fabricated proof identity.

Batch output `{profileId,groups}` contains `{equipmentId,sourceEquipmentId,aggregate}`
for every group. Bound output is `{profileId,equipmentId,aggregate}`. An aggregate
contains exactly equipment_id/fault_hours/covered_hours/active_hours/fault_pct;
source equipment_id equals the declared nullable/text source identity. All numeric
values are exact source decimal strings; only fault_hours/fault_pct may be NULL in
the reviewed source domain. Covered/active fields stay strings, including 0.0.
Group order NULL-first then Unicode scalar text is a declared native serialization
convention, not original SELECT order. No raw/confirmed/state/status/coverage grade
is inferred from these aggregate fields.

## Physical qualification and role boundary

Each binding records nonblank hardwareRef plus siteRef, analysisBoundaryRef,
qualificationKind (synthetic-hand-fixture/site-reviewed), temperatureStationEvidence,
waterCircuitEvidence, and resolvedProofProvenance. The station evidence identifies
which measurement is the supply leaving and return entering the *same declared*
chilled-water analysis boundary. This is not an assertion of pump position,
chiller port ordering, condenser circuit, feeder, served load or topology inference.
Optional proof signals record logical equipment-scope evidence beside that circuit;
they are not thermodynamic ports. Evidence strings being present only establishes
explicit input provenance, not an independent human/organization endorsement.

Every one of nine source roles has a binding record. Temperature roles must be
bound to their exact source columns. Optional roles may explicitly use columnNULL;
all corresponding row/column cells must then be NULL. An omitted source cell or
column is not filled silently. All rows carry all nine source cells; the adapter
must reject non-NULL data claimed unbound. A future file import tool may offer an
explicit NULL-materialization step with an exported transformed request.

`roles-proposed.json` distinguishes numeric threshold indicators from existing OBA
Boolean operating_status. Do not broaden that Boolean role or borrow schedule
roles. Numeric status/command cells retain source finite binary64 interpretation;
no command percentage normalization or inferred own/resolved proof is allowed.
No exact S223/Haystack/Brick mapping is claimed without a pinned witness and scope.
Root's schematic can anchor source-role names, while canonical role IDs/units remain
an explicit proposal pending vocabulary review.

## Source units versus canonical SI

Request units is exact `source-units-v1` or explicit `canonical-si-v1`, applied to
all bound numeric cells. Mixed/magnitude-guessed units are invalid. Source profile
uses DEG_C, L/s, kW, A and numeric dimensionless proof/command; canonical units are
K, m3/s, W, A and dimensionless. Preserve original raw request for exports/audit.

Canonical-to-source conversion is one binary64 operation per cell: temperature
K minus stored binary64 273.15; flow m3/s times stored1000; power W divided by
stored1000. Current/proof/command are unchanged. Do not reassociate operations,
clip, convert delta thresholds as absolute temperature, or convert through decimal
text and then claim the same binary64 result. Conversion can change source
threshold/equality or temperature-difference results. There is **no universal
round-trip, offset-cancellation or aggregate equivalence claim**. Source-unit mode
performs no conversion and preserves signed zero and subnormal bits.

Converted finite values are admitted even when a finite nonzero input underflows
to signed zero (power conversion); this explicit adapter behavior is disclosed.
Overflow/nonfinite conversion refuses `unit_conversion`, before any scientific
fold; it is not source SQLSTATE22003. Consumed input numbers must first be finite
binary64; bool/string/object never become numbers. Nullable cells remain NULL.
Independent conversion fixtures use exact bit/rational arithmetic, separate from
all source expected rows. Only precisely identical converted source inputs may
reuse an existing source aggregate oracle. Arbitrary Kelvin data does not inherit
source-unit conformance merely because units are dimensionally compatible.

Parameters are explicitly `source-tuner-v1`, with pollSeconds and ordered overrides.
Keep source min_dt K, confirm_min minutes and require_run_proof, plus original old
alias removal/new-name precedence and retired controls. No canonical-seconds
parameter route is exposed before separate arithmetic/priority controls. The
private/source renderer arithmetic uses the actual formatted confirm_min*60
literal; it must not be replaced by an unproved duration cast.

## Public diagnostic priority proposal

1. Validate compiled named CHW physical card, exact pipeline/output references,
   registry profile/language record, source pins, full authority closure and exact
   closed manifest/capability membership **before selector or payload access**.
   Any unavailable/malformed/stale closure returns profile_unavailable with fixed
   profile/rule context even for wrong selector/poison payload. No ancestor checkout
   resource fallback in installed artifacts; only exact canonical development layout.
2. Exact external selector, otherwise rule_identity without payload access.
3. Strict UTF8 JSON, duplicate decoded keys at every depth, surrogate validity,
   named NaN/Infinity refusal and lexical open-container maximum96 (root counts1,
   braces in strings ignored). Wrong payload transport kind is request_shape.
   Huge valid JSON numeric lexemes may remain in an ignored old alias; strictness
   is not a global finite-number pass over ignored values.
4. Closed adapter/root identity and shape, then physical bindings in declared list
   order, duplicate source binding keys, exact role/unit records and source identity
   PG text restriction (pinned witness docs/evidence/oa1-pg-text-type-witness-20261216; no decoded NUL; empty/text/null source keys remain valid).
   Hardware/evidence nonblank uses Unicode White_Space25. No broad NUL restriction
   on unrelated provenance or ignored legacy values; invalid JSON NUL is strict_json.
5. History/column admission in input order: declared binding per key, exact columns,
   clocks/calendar/unique-per-key, numeric kinds/finite values and explicit unbound
   NULL consistency. Bound facade additionally requires increasing clocks. These
   are native binding/columns/timestamp/numeric_cell refusals, not fabricated SQL errors.
6. Source-tuner validation: poll first, legacy alias removal/new value precedence,
   retired key priority, then surviving override insertion order and ranges.
7. Convert admitted canonical cells in input row/role order, if requested; then
   handwritten per-group source arithmetic in declared native group order. Any
   failure is atomic. Only proven float_overflow/float_underflow paths may map to
   source_execution_error/SQLSTATE22003. No generic codec error becomes22003, and
   source42703 is not manufactured behind a public required-column refusal.

Public diagnostic outer shape is fixed profileId/ruleId plus error{code,path,message}
and optional sqlState only for source_execution_error. Explanatory native messages
are original stable prose, not promised verbatim PostgreSQL/renderer quotations.
Paths address the original request, never a hidden converted/reordered coordinate.
Root/API/card gates and multi-error order require independently frozen controls.

## Schema/card migration proposal

Actual baseline spec is0.5.0. A future explicit additive0.6 migration should preserve
all existing card/profile/capability branches and add the closed chilledWaterLowDelta
branch, bidirectional exact id/pipeline/output/schema constraints and aggregate-only
Level1 profile membership. A draft lives here, outside spec/rules; it does not pass
itself off as a registered schema. No live VERSION or generated declarations change.
Draft schemas are structural; semantic checks handle clocks, lengths, finitebinary64,
exact case membership/digests, binding-key identity and referenced evidence custody.
No JSONSchema uniqueItems substitute for unique decoded (ruleId,caseId) membership.

Keep global/native-sample capabilities NIM even after future P/R aggregate-profile
qualification. All other four profile languages remain NIM. No aggregate proof
is Level2 state/segment coverage. The runner/report/matrix needs a disjoint CHW
profile namespace and exact Level1 comparisons, preserving global/OA/SZ counts.
Any portal example shows educational reference screening, units/source identity,
exact decimal summaries and downloads; no commissioned-control interpretation.
A future isCanonicalRule regression must explicitly exclude chilledWaterLowDelta,
using the real new card. RuleMeasurementContext needs the water-boundary branch,
not an AHU fallback. Hide legacy equations/defaults when the exact raw profile is
selected. Actual WASM/worker/error/clear/export and browser accessibility remain
separate qualification dependencies, never inferred from native SDK admission.

## Corpus, packaging and dependencies before production

The67 frozen observations comprise64 successful source cases and3 source errors.
Public source42703 cannot bypass required-column admission: retain it as a private
source obligation, and freeze a *distinct* public missing-column diagnostic case.
The other66 observations can be wrapped with explicit qualification/outer metadata
without changing a single scientific decimal value. All seven minimum kinds are
retained (nullable missing-temperature is distinct from absent relation column).
Source/batch/error/hand evidence remain separate, including the excluded duplicate
source-clock ambiguity; canonical duplicate clocks have an independently declared
native refusal, not an invented source golden. New public controls do not retarget
source case IDs or rewrite original expected bodies.

Before production, freeze literal complete public requests and response projections,
with each science body tied to its exact original oracle member/hash. Freeze all
admission/transport/SI controls now; execute only after review. Then implement and
peer review dedicated facades/gates; qualify actual noneditable Python3.13
sdist→wheel and Rust1.85 packaged/extracted external consumers, exact raw CLI101-like
coverage sized to the actual CHW manifest, unavailable/NIM/malformed/stale physical
fixtures and nested-under-checkout missing-bundle negatives. No test-only descriptor
substitutes for those artifact gates. Build-time Rust failures are recorded as
build refusal, never invented runtime responses.

Package closure must include the exact new original SQL/renderer/helper pins,
source-contract/diagnostic schemas, immutable67 source/hand/wire authorities,
public corpus/controls, card/notes/figure, registry/membership and all runtime/shared
codec dependencies. Pin the full transitive index and lexical bytes. Hatch must
stage all force-included closure inputs to avoid diverting ordinary importable
helpers. Installed root selection must not borrow ancestor resources. Rust generated
mirrors/inventories regenerate only from declared normative changes with a separate
ledger, preserving old SQL→SZ→OA/APAR historical guards through narrow reviewed
byte projections. Full lint/types/tests/conformance for touched languages follow;
no source oracle replay, science expected edit, global report refresh or performance
claim is needed to author this proposal.

## Frozen proposal packet

The initial source-only packet includes66 literal source-history requests/expected
projections, all seven source-hand kinds,29 bound/transport/admission controls,
five batch admission controls,12 independent rational/bit conversion controls and
three pre-payload gate declarations. These are frozen before public code or
conversion execution. Source42703 remains an explicitly excluded private authority
case with a distinct public columns control; the other two source22003 cases retain
source SQLSTATE plus an expressly authored public message projection. Source
aggregate bodies are not recomputed. Partial code/path or acceptance-only controls
are labeled and cannot be counted as complete scientific conformance.
