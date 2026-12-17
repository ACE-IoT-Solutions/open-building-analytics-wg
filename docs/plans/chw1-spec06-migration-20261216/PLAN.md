# CHW-1 additive spec0.6 migration — source plan only

Prerequisites: reviewed private41a3a9fc, proposal52fbddb5, public source76686090 and
portable669bb7ef. Combined schema baseline is2f750d87 (including4768b057R3fix) (current canonical schema
85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778), including exact
VPACC R3 admission. This plan does not apply a live change, run a validator/evaluator,
build, generate types or enable any capability. No new worktree is needed.

## Version and preserved scope

Follow spec/README.md Review and versions: spec versions are independent of package
versions; draft/reviewed/verified are distinct from language cells. Add0.6.0 to
readable card versions0.2/0.3/0.4/0.5 and retain their byte-exact cards/vectors and
existing policy/transport namespaces. Append the CHW profile version mapping;
update current/metadataCurrent to0.6.0 and add a dated changelog entry explaining
aggregate-only Level1, explicit physical adapters and initial unavailability.
Do not rewrite old changelog entries as if they described later qualified scope.
No published package version or deployment is implicitly authorized by spec metadata.

Actual migration is a new reviewed source batch. Rebase/merge the additive CHW
facade first, resolve only documented metadata overlaps, and freeze the combined
source/schema/roles/corpus before artifact qualification. No original source query
or scientific expected is regenerated. Existing OA/SZ/fixed-six/VPACC/APAR/schedule
contracts remain distinct. Global/native-sample CHW stays NIM in every language.

## Exact schema edits

The baseline pipeline union has11 branches and top allOf has10 entries. Preserve
all existing values, including R3, under an exact new migration projection:

1. Append closed chilledWaterLowDelta pipeline and CHW aggregate-output branches.
2. Wrap only the current allOf[0] conditional as the ELSE of a new explicit CHW
   condition; its THEN is the closed CHW card contract. This bypasses generic
   sample-series requirements without changing the old ELSE subtree.
3. Add reverse id=openfdd.chw-1→exact CHW pipeline+outputs, and reverse presence of
   its profile capability in ANY language→same exact id/pipeline/outputs. A foreign
   card cannot borrow the profile; the CHW id cannot select a valid legacy branch.
4. Permit capability/membership-v2 Level1 as already versioned; add no classifier,
   supplied/derived state, segment, raw/confirmed or policy-obligation fields.
   Constrain all six CHW GLOBAL records to not_implemented/pathNULL. Initially all
   six profile records also NIM/pathNULL, even though source functions exist. The
   schema must ALREADY permit exact P/R implemented/entrypoint alternatives so a
   later physical positive FULL card is schema-valid; other four stay NIM only.
5. No new generic math operand or executable AST node. Source equation symbols are
   explicit source-Celsius/derived quantities, without misleading canonical-K role
   links. Physical role linking is provided by the separately closed role-binding
   table/measurement-context, not a claim that source°C is canonicalK. Keep every
   existing foreign operand exclusion; prohibit stage/source/apar/vpacc/unitary/
   aircx/economizer operands on this aggregate branch.

schema-attachment-plan.json names every attachment and exact fixed IDs. The new
card branch must fix family openfdd/status draft/specVersion0.6.0/logic procedural,
profile/output/source/schema refs, Level1 and exact required/optional role+SI units.
Unknown fields/cross-contract fields refuse in schema and semantic validator.
Structural JSONSchema uniqueness never replaces semantic unique(ruleId,caseId),
source key identity, canonical-role identity or exact closed membership/digests.

After implementing the reviewed patch, freeze its canonical AFTER hash. A new
chw_schema_custody projection accepts only that whole known postimage, removes
exact added branches/wrapper and asserts canonical85e3c8e... BEFORE. Unknown schema
mutations remain untouched and fail the existing R3→OA→SQL→SZ→schedule guards.
Do not update/replace any old pin/preimage/receipt. Copy the new witness closure
into isolated historical fixtures. New overlay routing must not bypass the existing
exact3Rblock/SQL6/SZ14/APAR28 card guards or change unrelated protected content.

## New schemas and literal corpus registration

Register spec/chw-low-delta/v1 request/response/diagnostic/binding/parameterization/
columns/row/aggregate plus source-binding/canonical-binding. Copy the reviewed
10draft schema bodies, adding stable local $id values and schema prose only under
an explicit schema byte ledger. Semantic strictness remains max96 open containers,
UTF8/surrogates/duplicate decoded keys, finite consumed binary64 cells, per-key
unique exact UTC microseconds, source identity NUL restriction and explicit units.
Changing a schema locator is metadata; no numeric expected value may change.

Add case.schema.json for the66 complete source projections. Each closed case has
id/ruleId/profileId/kind/resultKind, exact request/expected refs, comparison=complete-
envelope, original hand ref and original source observation ref (path+SHA). Bind
basis/resultKind to the EXACT slug, known hand and known original raw source body,
not merely any hash-valid member. Map every duplicate/foreign/missing/stale member
or wrong profile/output ID to metadata refusal. Unknown profile IDs may retain
existing open-string schema compatibility but semantic loading must reject them
before report acceptance; preserve Level1 vs Level2 discrimination.

Copy the66 frozen raw public requests and expected bodies byte-for-byte to
rules/openfdd/chw-1/native-vectors/<slug>/{request,expected}.json. Their source fields,
decimal text, group ordering and two expressly authored public22003 diagnostic
projections remain exact. Add authored case metadata separately; pin copy custody.
Retain67 original source observations: private source42703 stays a distinct source
obligation, while the absent public column is its separately frozen columns refusal.
Never relabel one as the other's exact native error. All seven minimum kinds remain
healthy/fault/boundary/missing/gate_off/gap/irregular; retain original35kind mapping
and explicit supplemental boundary classification without inferring it from output.

The closed membership-v2 manifest has EXACT66complete cases and availability
metadata_only. Every entry has case/request/expected refs and hashes, proper Level1
output/transport/authority IDs and exact source-preservation inventory. Exclude the
29partial/acceptance transport checks, five batch controls,12bit conversion controls
and pre-access/layout/resource controls from complete-science report case counts.
Keep them as independently pinned contract/packaging obligations, with their honest
assertion scopes. Do not merge fixed-six or SZ policy cases into this namespace.

## Full card, prose and role definitions

card-definition.json specifies every required non-capability field of the new
normal RuleCard, rather than the minimal development prototype. Exact per-language
records are described in capability-record-plan.json; membership digests are
computed ONLY from frozen final files after review, never zero/dummy placeholders.
The actual card is materialized after those exact bytes exist. Status stays draft,
reviewers[] stays empty until real named review; agent checks do not become human/
organization endorsement. Card teaching prose must describe language availability
by explicit records, avoiding transient all-language-unavailable claims in immutable
physical/math prose that would become stale on later profile admission.

Append nine complete OBA canonical role records, preserving every old record in
order and content. Use the amended mapping from role-kind-audit/roles-amended:
absolute supply/return temperature K; current A; power W; flow m3/s; four distinct
numeric dimensionless screening indicators (command, pump status, chiller status,
resolved status). The command is chilled_water_screening_pump_command. Existing
chilled_water_pump_command Boolean/Binary-OnOff upstream meaning is NOT widened.
Keep source JSON key chilled_water_pump_command and every original52 source mapping
as historical evidence. Existing°C source role definitions stay byte-identical.

New roles are original local OBA proposals with grounding oba:<id>, valueType number,
no Boolean enum/percent normalization, no automatically imported upstream ranges,
and no asserted whole-role S223/Haystack/Brick equivalence. Put exact sourceRole/
canonicalRole/sourceUnit/canonicalUnit associations in role-bindings.json, pinned to
the upstream book45938c32... and source16b34032. Keep four numeric extensions distinct
from upstream Boolean roles; five numerical quantities use explicit declared SI
conversion, with no universal offset cancellation/round-trip equivalence.

Card canonical parameter metadata is SI teaching-only while GLOBAL targets are NIM:
pollSeconds(s),confirmationSeconds(s),minimumDeltaK(K),requireRunProof(1). It does NOT
create a canonical-seconds native adapter. Selected exact profile exposes only its
separate source-tuner-v1 pollSeconds/ordered min_dt,confirm_min(minutes),require_run_proof
and declared legacy alias priority. Do not silently map canonical sliders into raw
source parameters. Canonical request units affects numeric cells only; source-tuner
units remain explicitly labeled. Raw-source and canonical-cell forms remain distinct.

Write original production notes with14DOD sections: scope, applicability, stations,
units/adapters, defaults, instantaneous predicate, ranked physical proof, row startup,
holds/gaps, inclusive confirmation, exact summary/NULL behavior, worked example,
limits/pandas differences and conformance/review/availability. Source example:
six300s observations supply6/return7, pump/resolved1, startup3 and confirmation900s
produce300fault/1500covered/active seconds=20%. Preserve exact source decimals in
vectors rather than rounding them into prose-derived expected data. Explain NULL
source-key correlation and per-group proof/state isolation, atomic errors and no
physical-health inference. New figure bytes are original source-flow and qualified
water-boundary assets; preserve historical draft notes/figure bytes as history.

## Registry, consumers and initial unavailability

Add exact named registry entry for the metadata_only manifest. Normal loader/runner
must recognize CHW separately and refuse every language until its own qualification.
Default P/R gate constants now reference a minimal lab prototype. That prototype's
card SHA/authority snapshots MUST be replaced by the reviewed full-card/0.6closure,
with an exact old/new ledger, BEFORE actual package proof. Do not merely flip the
prototype's three postimages. The779/v3 gate proof and old775/v2science retain their
historical labels; they are not production-artifact proofs for the full card.

Add TypeScript declarations by types:generate then types:check; run actual frontend
checks with actual qualified WASM declarations if used, never invented stubs.
isCanonicalRule must explicitly exclude chilledWaterLowDelta with a real-card
regression; generic streams/state controls must not appear for aggregate output.
Level1 portal/report badges remain separate from global/sample coverage. W4 diagram
and role-table anchors use the amended canonical command ID, with a NEW selection
proof; old W4 8-browser evidence remains under its old mapping. No RulePage dummy
card or premature production switch. Profile examples require later real worker,
request-fidelity, lifecycle/accessibility and full output/exports qualification.

## Qualification order after source/metadata review

1. Validate full new schema/card/roles/manifest and exact reverse/foreign guards;
   test all old branches and exact historical projection. Generate owned mirrors/
   indexes/types only with a per-file generation ledger. No source oracle replay.
2. Keep language records NIM. Qualify actual unavailable packages/normal preflight
   first, including missing bundle under checkout, malformed/stale closure and no
   payload access. Python staging must preserve every ordinary importable helper
   and own bundled input (avoid force_include automatic-source collisions); Rust
   build uses only its crate-local hash-pinned bundle, never checkout fallback.
3. Freeze an ordinary physical positive three-file metadata overlay from the FULL
   reviewed card (selected profile P/R path+status, qualified manifest, registry ref;
   all other targets/global stay NIM), with mechanically generated mirror deltas.
   Build Python3.13 sdist→wheel/noneditable and Rust1.85 packaged/extracted external
   consumers. Exercise DEFAULT actual APIs, complete66 envelopes, all controls,
   whole-byte CLI output/exit and real physical negatives. Lab root hooks do not
   substitute. Record real build refusals separately from runtime diagnostics.
4. Independent source/artifact/custody review precedes an explicit P/R PROFILE-only
   activation. Card remains draft; global all6 and other4profile languages stayNIM.
   Production runner/report captures use exact original full envelopes under a
   disjoint CHW Level1 namespace. No restamp or retargeted scientific expected.
5. Only after combined source/spec/artifact freeze refresh affected global and
   profile reports with actual execution; regenerate matrix/catalog assets from
   those current reports. Do not reuse old source digests. Full touched-language
   quality/required PG+AX/mutants coexistence is a separate declared actual scope.

Publication/registries/deploy, other CHW rules, DuckDB/R/AX/CDL/WASM admission and
performance remain outside this migration. No numeric budget is claimed by this
source design; any later capacity/browser campaign needs independent large-history
controls, actual full-output proof and Root's separate CPU-quiet authorization.

Global expressible is true with reasonNULL for all six: an unavailable generic
interface is not a demonstrated language inexpressibility. Profile/global status
remain independent. Pipeline roleBindings names mapping DATA, not JSONSchema;
binding.schema.json remains the separately registered binding schema.
Root independently executed currentv3 P/R66+29+5+12 and new W4command-anchor8browser
proof after source integration; those exact receipts need no duplicate replay.
