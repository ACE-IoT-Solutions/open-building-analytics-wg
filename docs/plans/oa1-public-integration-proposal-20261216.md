# Proposed public OA-1 aggregate-only integration

Status: DOCS ONLY for Root/independent review. Source/private candidates stay
frozen at fffac1aa (Rust source 044ef4a4, Python source d101039b). Nothing here
registers a schema, card, capability, manifest, runner, API or UI. This is
educational reference screening logic, not commissioned ventilation controls or
proof of ventilation adequacy.

## Adopted source and explicit scope

Use the approved separate identity:

- rule/card: `openfdd.oa-1`;
- evaluation profile: `openfdd-minimum-oa-postgres-16b34032-v1`;
- primary source: original PostgreSQL OA-1 at Open-FDD commit
  `16b34032255f76fc4ff527c094c1b63f6f7085bd`;
- result: Level 1 exact source aggregate, never a generic Level 2 sample result.

The [draft contract and schemas](../evidence/oa1-canonical-contract-draft-20261216/CONTRACT.md)
plus preserved diagnostic-v1 and explicit depth 96-v2 amendment are the review
basis. Native calculations are handwritten. Original renderer/source witness
bytes and original hand rationals remain separate from native source. The
missing-eight-source-files receipt and exact Git supplement stay preserved;
original intake pins are not rewritten to conceal missing closure.

The fixed-six AHU screening profile remains exactly six members. No enum or
unknown-ID fallback admits OA-1 there. SZVAV's derived-profile success does not
satisfy OA-1, and this work does not close SZ's 363 legacy/155 shared-policy
obligations or supplied-state scope. OA-1 has no supplied-state input or
classifier inference. Its operating_status is explicit resolved source proof,
not a state derived from temperatures/fan data.

Adoption is PostgreSQL-specific. The notebook/cookbook/pandas variant remains
separately cited, with a per-rule adoption/difference ledger; native Python is
not evidence of parity with upstream pandas. ECON-4 near-duplicate caveats stay
visible. Do not merge either rule because their teaching equations look similar.

## Review and authority prerequisites

Root has reviewed the physical/arithmetic source packet, all 74 original raw CSV
assets/all 75 bound projections, Python/private Rust designs and depth 96 contract.
Private Python 169 tests and Rust 12 test functions are bounded regression evidence;
independent frozen hand/source vectors establish their covered scope. Root's
code/dataflow review is not a substitute for the requested independent Rust
candidate review or a public transport/admission review.

Before production code moves, obtain an independent review of the exact frozen
Rust module/parser, conditional NUMERIC scales, ordered aliases, raw-kind/Unicode
and availability boundary. Preserve first setup/format/clippy outcomes and the
first 125-pass/two draft-NULL-projector failures. The approved source-witness-only
correction must remain explained: COPY NULL '\N' applies to numeric fields,
while equipment_id is literal text. Original SQL outputs/rationals are untouched.

## Card, schema and registry proposal

Author an original card, notes and accessible figure under the new exact OA-1
card path after review. Record source adoption, SI/source-unit boundary,
physical topology/stations/fan ownership/proof provenance, parameters and fixed
safeguards, startup ROWS behavior, confirmation, gaps, minimum fallback and NULL
priorities. The logic tree/figure must show the actual source procedure and
aggregate output; it must not claim a complete tri-state public sample API.
Code remains MIT, original prose/figures CC BY 4.0, and upstream/PostgreSQL notices
retain their existing terms. Do not copy licensed guideline clauses/tables.

Promote the five reviewed draft schemas into an explicitly versioned profile
namespace under spec/ only after schema review. Register the exact profile/rule,
request/result/diagnostic IDs, source contract authority, output level and closed
membership reference. Coordinate rule-card/profile-capability/profile-registry/
membership schemas and their exact-type validators; do not insert unknown fields
into closed published schemas. Use the repository's approved schema-version and
migration policy; the present proposal does not declare old clients compatible.
Run types:generate after schema changes, commit the generated types and require
read-only types:check and all schema validators to pass.

Recommend a profile capability record whose public meaning is only this exact
aggregate profile. Keep ordinary generic/global capabilities unavailable while
the generic interface promises sample raw/confirmed outputs. Record a distinct
exact wrapper path per language and a content-pinned authority/membership manifest.
An absent/unknown/malformed/stale profile record fails closed. Never infer global
availability or a fixed-six capability from a passing OA profile report.
The precise metadata record/version is a schema-review dependency, not an ad hoc
extra field. Other languages remain explicitly not_implemented until actually
implemented and verified in this scope.

A public diagnostic-v1 schema should explicitly bind profile/rule identity,
code/path/message and optional source SQLSTATE; it must omit equipment identity
when admission fails before payload. Decide standard public unavailable-code
mapping separately from private candidate_unavailable, preserving private
history. Review all admission/transport errors before generating public refusal
vectors; private exceptions are not automatically the public wire contract.

## Public APIs and availability ordering

Propose a dedicated Python `minimum_oa.evaluate_exact` module and Rust
`minimum_oa::evaluate_exact` facade, with native raw-byte/text paths. Final names
and signatures require API review. The current Rust module is cfg(test)-only;
removing that fence and exposing a production implementation is an explicit
reviewed behavior change, not a packaging flag flip. Python private modules are
not public exports or installed SDK evidence today.

Native availability must validate the exact compiled physical card/profile/path/
authority/manifest before touching payload or opening a user file. Root/source
identity checks precede clocks/columns/parameters/arithmetic in the reviewed
protocol. Reject bad UTF-8, decoded duplicate keys at every depth, lone Unicode
surrogates and named nonstandard constants; enforce 96 open containers outside
quoted/escaped data. Preserve raw numeric lexemes, signed zero and ordinary
1e400 in a discarded legacy alias; do not globally reject a numeric value that
the source adapter intentionally ignores. Source override ordering remains
ordered, not a sorted JSON map. Shared decoder defaults stay unchanged.

Keep canonical and source-tuner adapters separate. The canonical confirmation
seconds /60 then source *60 binary64 route is explicit, including tiny values
rounding to0; it is not algebraically equivalent to directly supplying seconds.
Keep the source alias pop/new-name-wins validation and retired-before-ordered
failure priority. Preserve the stated narrower finite-cell, strict UTC clock,
unique instant, offset/calendar and source-unit domain. No implicit unit/state/
topology/weather binding or silent input sorting/coercion is introduced.

## Manifest, corpus and conformance reports

Recommend one closed scientific manifest with 101 singular request IDs:
75 explicit bindings derived from 74 original deterministic source cases, plus
15 and 11 separately frozen source branch controls. This includes 12 source 22003
refusals. Two-equipment original input is split into disjoint explicit bindings;
empty input has an explicit equipment identity and aggregate:null. Pin each raw
request, expected result/error, source oracle/rational attribution and the group
split proof. Original 74 raw CSV bytes/archive remain authoritative evidence; decimal
text/null expectations are labelled projections, not candidate-generated values.
Review the proposed 101 membership before registration; do not count grouped source
rows, refusal controls or repeated routes as additional independent goldens.

The seven minimum kinds are already present in this corpus:

| Kind | Frozen original hand case |
|---|---|
| healthy | healthy-fraction20 |
| fault | fault-default |
| boundary | fraction-equality15 |
| missing | missing-mat |
| gate_off | proof-off |
| gap | gap-breaks-confirmation |
| irregular | irregular-early-long-hold |

They are minimum coverage, not a substitute for all boundary/NULL/gate/clock/
parameter/isolation controls. Keep alias 23, primitive 8, subnormal 4, ordinary 14
formatter, depth 7 and additional raw admission controls in separately named
contract/policy scopes; do not inflate 101 science coverage with those components.
Once the public diagnostic schema is approved, add separately frozen public error
and priority vectors without changing original source errors or private history.

Add explicit profile dispatch before generic CSV/sample evaluation in each
participating runner. Fresh actual public API/CLI execution compares complete
aggregate envelopes: exact membership/types/identity, decimal strings including
scale, NULL versus literal zero and aggregate:null. No float-hour tolerance
replaces exact source-string expectations in this scope. Raw response/error bodies
are retained; unknown/missing/duplicate/cross-profile IDs and stale source digests
fail closed. Reports carry Level 1, profile/output-contract/version/authority IDs,
actual tool/runtime and current source/corpus digests.

Use a versioned profile-report schema and disjoint matrix namespace. Preserve
existing .languages/global fields and fixed-six/SZ required membership exactly.
A Level 1 OA report cannot satisfy Level 2, another profile or an old legacy scope.
Unexecuted languages/scopes remain unexecuted/unavailable, with no fabricated pass
rows or digest patching. Full decimal portability remains a bounded proof claim,
not a theorem inferred from passing101cases.

## Minimal portal and WASM proposal

Initially show the exact source contract, explicit binding, seven downloadable
raw examples and code/authority links. Until separately admitted, the examples
remain read-only downloads with unavailable evaluation controls. Never present
legacy generic parameters/defaults as this raw profile's values.

After fresh WASM admission, run only the native Rust evaluator in a worker.
Recommend fixed OA-specific preflight/evaluate entry points; their exact names
and diagnostic contract need review. The approved request's profileId/ruleId are
literal wire fields, unlike unrelated implicit-profile transports. RPC unknown
selectors are explicitly transport errors, not invented native science refusals.
Check availability before payload/file reads/worker boot where applicable, and
again natively. Bridge literal unpaired UTF16 must refuse before lossy JS→Rust
conversion; escaped JSON remains raw text. File decoding is fatal UTF-8, never
File.text repair. Main-thread code does not parse/reencode scientific requests
or implement rule math.

Result UI is a small labelled table: exact equipment identity and source
fault_hours, covered_hours, active_hours, fault_pct, with original decimal text
and separate unit labels. Keep full precision as text; no Number conversion,
rounding, ellipsis or percent localization changes. NULL is labelled source NULL;
aggregate:null means no source output group. Zero fault is not labelled healthy
or adequate ventilation. Explain source covered/active meanings and retrospective
confirmation in original prose. No row plot, invented 200-row trace, sample verdict,
state classifier or control recommendation is inferred from these aggregates.

Fresh evaluation produces one complete current result. Source edits/Clear/route
changes/error/supersession invalidate native activity and exports immediately;
no old result may commit after a newer request. Retain exact original request and
native response for downloads; do not JSON.stringify a parsed response as an
"exact" native export. Keep assets/evaluation local with no outbound receiver.
Keyboard, narrow-mobile, 200% zoom, Unicode/long decimal/select/copy, named source
fields and accessible empty/NULL/error distinctions need actual browser proofs.
Source/result downloads and all source/schema/diagnostic assets must be byte-checked
at the actual mounted production URLs, not merely present on disk.

Level 2 and future three-state raw/confirmed outputs are a new scientific contract:
aggregate hours/percentage cannot determine each sample's true/false/unknown.
Do not backfill or reverse-engineer a trace from aggregates. Any later sample
extension needs independent per-row/cut authority, explicit unknown/assessment
semantics, versioning and separate conformance; Level 1 success remains Level 1.

## Packages, artifacts and performance gates

Rebuild from the final reviewed merged production source, never reuse the private
unit-test binary or prior package receipts as current SDK evidence. Verify Python
3.13 sdist→wheel noneditable API and any JSONL/CLI routes; extracted Rust 1.85 core/
CLI packages with external consumers; positive physical OA profile, unavailable
and malformed profile fixtures, admission-before-payload/file guards and unrelated
fixed-six/SZ coexistence. Preserve package source/docs/authority/bundle/lock/notice
closure and exact compiled metadata. Unique environments/targets/caches avoid
editable cross-fixture contamination; keep used binaries before cache cleanup.
Fresh WASM uses pinned wasm-pack 0.15.1, recursive binding snippets and actual HTTP
assets, with complete scientific/Unicode/lifecycle/exports/browser proofs.

R, DuckDB, PostgreSQL, Axon/Fantom and CDL each require their own handwritten/native
or reviewed expressibility decision and actual language artifacts/tests/reports.
Original PostgreSQL source probes do not implement the project's SQL runtime.
CDL cannot be called conformant from a translated equation or generated draft;
aggregate/procedural expressibility and executable verification stay open.

Do not transfer SZ/FCU latency results. Before any OA optimization, author and
independently review OA-specific 2k/100k hand histories and complete aggregate
expectations. Measure actual native/serialization/transport/UI stages first.
Retain original 5 ms worker/16.7 ms user-source-edit+Evaluate→complete-fresh-summary
criteria, full histories and original precision; UI endpoint is the complete
aggregate, not an invented Level 2 table. Execute once per changed qualified
artifact only after independent functional review and an explicit quiet lease,
retaining cold/first outcomes/all raw samples and failed predecessors. No budget,
cohort or endpoint relaxation to manufacture admission.

## Workplan audit and completion boundary

| Workplan item | Established for OA-1 | Still open before closure |
|---|---|---|
| S1/S2/S3/S8 | reviewed isolated contract/bindings/diagnostic-v2 | public schema/version/registry/card review |
| S4/S5 | seven minimum kinds and full source operation review | original teaching logic/figure and registered Level 1 vector format |
| S6 | frozen rationals, original raw decimals, Root source/binding review | independent Rust candidate/public-protocol review |
| S7 | private exact corpus execution | closed101manifest, fresh public runners/reports/matrix |
| C3 | one pinned SQL adoption and caveats investigated | card/page, cookbook/pandas adoption ledger, source cross-links |
| PY3/RS4/RS2 | private Python 169 and Rust source-controlled tests | production APIs, installed artifacts, WASM/CLI, fresh coexistence |
| SQL3/R3/AX5/CDL5 | source witness/input contract available | actual per-language implementation/expressibility/artifact evidence |
| W2/W3/W6/W7/W8/W11 | concrete aggregate-only UI design | content, native worker/browser, accessibility/capacity/performance proof |

The immutable intake's 62 remaining IDs are its historical baseline. The later
fixed-six batch accounts for 6 distinct IDs, giving 56 remaining in that derived
ledger. OA-1 can close one of those 56 only after its C3 card/page/adoption and
profile acceptance criteria actually pass; then the derived ledger would show 55.
Do not edit the old 89=27+62 partition or mark 56 complete now. This proposal closes
no whole workplan, language breadth or other cluster. Quiz remains skipped per
user direction; repository archiving, public third-party naming and outreach
remain pending and are unrelated to this integration.
