# CHW-1 aggregate browser baseline after the joint metadata recut

This is an implementation proposal, not an executable browser qualification.
The inspected source is 7133296e; Root's normal-route integration is 672c3ea8.
The existing Python/Rust profile establishes Level 1 aggregate conformance.
Global CHW capability and the four other profile languages remain unavailable.
The source/SDK and normal66 receipts retain their own historical source epochs.
No old WASM binary is evidence for the newly admitted CHW profile.

## Dependency and build boundary

Wait for Root's joint R17/APAR-schema/CHW-notes metadata recut and its reviewed
native authority closure. That work may legitimately change the authority index,
compiled card, contract or qualification hashes. Use its exact committed versions
and separately record every delta from cc838288/d216c41b and the original three
postimages. Preserve all old receipts and never substitute a new hash into them.
Only then synchronize the ordinary Rust bundle and build once with the pinned
wasm-pack 0.15.1 workflow. Freeze Rust/compiler/bindgen/optimizer identities,
crate lock, source, snippets, package bytes, production dist and served HTTP bytes.
The new browser source may be authored before that checkpoint, but no compiled
availability or final-source claim can precede it.

## Dedicated native boundary

Add `oba-wasm/src/chilled_water.rs` and re-export two additive functions:
`preflight_chilled_water(id: JsValue) -> String` and
`run_chilled_water(id: JsValue, request: JsValue) -> String`.
They mirror the reviewed OA whole-request transport, calling the already-written
`oba_rules::chilled_water` API. There is no caller root, descriptor, supplied state,
profile argument, alternate kernel or parameter conversion in this bridge.

First call fixed named native preflight with CHW RULE, before inspecting or
converting the caller selector. Then validate the exact selector. Only after
both may the adapter copy genuine Uint8Array bytes, or accept a well-formed
scalar-value JavaScript string as UTF-8. The OA intrinsic brand-copy and
pre-conversion UTF-16 scan provide a bounded pattern; do not use arbitrary
`toString`, property-driven coercion, proxy traps or lossy replacement. Wrong
payload kind, detached bytes and literal lone surrogates use the existing native
strict_json path, with its complete CHW envelope. Escaped JSON surrogates stay
original raw input for Rust. Invalid UTF-8 bytes remain bytes and reach native
admission unchanged. Source preflight/card/authority refusal precedes all these
payload operations. Copy the required inline-JS snippets with package assets.

Return the exact native complete JSON string. Do not translate CHW errors into OA
errors: CHW `error.sqlState` is optional and present for the proven source22003;
OA's `sourceSqlState: null` field is a different contract. Add CHW to the generic
sample-route aggregate guard so its rule ID cannot enter row-series APIs. Keep
the existing OA and other exported functions unchanged.

## Worker ownership and bounded presentation

Add a dedicated `chilledWater.worker.ts` and small `lib/chilled-water` modules.
Boot checks the exact RPC profile selector separately (`rpc_profile`, not an
invented native refusal), then calls actual compiled native preflight. Never
fetch, decode or inspect a request while the actual profile is unavailable.

Evaluation releases any old result, preflights, preserves an immutable copy of
the original string/bytes and performs exactly one full native evaluation.
The baseline keeps the complete native result JSON in the worker. Parsing that
response is allowed only for output-shape validation and bounded presentation;
never JSON.parse/re-encode a request or calculate any scientific quantity in JS.
Do not introduce a new opaque native owner or typed optimization before an actual
stage profile justifies it. The baseline may retain both the complete serialized
result and the worker-side parsed aggregate graph, with its memory cost explicit.

The protocol returns a fresh session/sequence token, result mode and complete
outer metadata. A bound response has one five-field aggregate or null; a history
batch has all returned group records, each with physical equipmentId, nullable
sourceEquipmentId and all five native aggregate fields. These identities are
not interchangeable: unlike OA, the source aggregate equipment_id may be null,
empty, or different from the independently qualified physical ID. Never trim,
coalesce, infer a label or apply an override by JS key lookup.

A window request exposes at most 200 complete group records to the main thread,
with total count and pagination. Preserve native group order, every key/value,
nullable source identity and decimal lexeme; the UI must make every later group
reachable. Validate safe integer, nonnegative, finite starts/counts, including
explicit -0 rejection, and cap count at 200. Do not truncate the evaluated dataset
or fabricate observation/segment rows: this profile has aggregates only. A
single bound-null result and an empty batch are distinct complete native results.
Export returns the worker's original request and exact complete native JSON,
independent of the visible page. The bounded view does not replace full export.

Boot, new evaluation, Clear and disposal release retained results. A failed RPC,
including bad window/export or a stale token A used after result B, invalidates B
as well, following the conservative OA/FCU policy. Runtime failure terminates the
worker and rejects every pending call. No result cache or replay by request hash.
Fresh evaluation always reaches the native function. Direct bridge responses are
whole native envelopes; RPC failures remain separately labelled transport errors.

## Workspace and existing assets

Add `ChilledWaterWorkspace.vue`, keyed by actual rule identity, only on the
registered chilledWaterLowDelta branch of RulePage. Existing generic playground
exclusion remains. Reuse the real card, original nine-role drawing and literal66
projection already published by `scripts/chilled_water_presentation.py` through
`Rule.chilledWaterPresentation`; do not create a dummy card or second golden pack.
Verify all 198 literal asset bytes against their frozen references when serving.
Load the exact request bytes via arrayBuffer plus SHA256 after actual preflight.
Case/expected downloads remain independent source evidence, never runtime input
for computing an answer. Public contract/schema/diagnostic links stay visible.

The availability predicate checks actual card identity/pipeline, exact profile
capability, Level1/output/authority/membership identities and the reviewed recut
hashes. It is a UI hint, followed by real compiled preflight. Native gate remains
mandatory. Unavailable UI must not instantiate a worker or read a selected file.

Provide a labelled raw JSON editor, literal-case picker, file upload, Evaluate,
Clear, page navigation and exact request/result downloads. Keep original file
bytes even if UTF-8 display fails; a fatal TextDecoder may show an explicit invalid
UTF-8 state, and Evaluate must let native reject the preserved bytes. A textarea
edit changes to the exact user's scalar text, without parsing or normalization.
Reject lone UTF-16 for text download rather than silently repair it. Source-unit
and explicit SI adapters both remain full original requests; teaching defaults
are not injected into either. No inferred physical binding or parameter slider
that pretends to preserve arbitrary raw requests.

Use revision tokens for file reads, fetches, worker calls and export. Source edit,
case change, Clear, card/availability change and route unmount invalidate active
result immediately. Commit a fresh view only after the fresh matching result and
first page arrive. Pending work cannot publish over newer input or enable stale
export. A native refusal is shown as its complete envelope, not a partial group
success. All groups are atomic: no successful prefix after a source22003.

Render all physical/source identity fields and all exact source numeric strings,
with explicit NULL versus empty text. Hours and fault percent are labels, not
Number conversions or locale rounding. Use text-safe Vue interpolation. A
bound-null result explicitly says no source aggregate group was produced; an
empty batch says zero groups. Page tables have captions, labelled keyboard
controls and horizontal scrolling without clipping decimal text. The complete
native JSON is downloadable; do not insert an unbounded multi-group pre block
into the main DOM. The five aggregate fields stay accessible on each visible page.
SCSS must retain viewport bounds at mobile width and 200% zoom, visible focus,
light/dark contrast and screen-reader status/refusal announcements. All numeric
results remain educational reference screening, not commissioned controls.

## First proof sequence

1. Inspect the recut checkpoint and freeze requests/expected references unchanged.
   Default actual compiled WASM preflight must distinguish unavailable, qualified
   and malformed/missing authority variants with poison selectors/payloads.
2. Run the 66 literal requests through actual direct WASM and actual worker.
   Compare complete native strings against the exact Rust raw wire output, and
   full JSON envelopes against independent expected data and registered response
   or diagnostic schemas. Keep all first outputs, stdout/transport details and
   every discrepancy. No Python/Rust normal66 or PostgreSQL oracle replay.
3. Cover valid Unicode pairs, literal unpaired UTF-16, escaped surrogates, invalid
   UTF-8, BOM, -0/subnormal/exponent text and original whitespace. Compare exact
   request bytes and native JSON exports; distinguish JS string versus byte scope.
4. Browser tests use actual compiled WASM and the real route/card. Include bound
   and batch examples, null/empty/source-key distinctions, source22003 atomic
   refusal, all fields, paging and exact full exports. Held-worker multi-edit,
   stale-token invalidation, failed boot/read/export, Clear and route/availability
   replacement must prove no stale publication or interaction.
5. Add mobile/desktop, keyboard, 200% zoom, axe and zero outbound data tests. Allow
   ordinary static asset requests and record them honestly; no receiver/analytics.
   Run TS/types, lint, worker boundary checks, unit tests and production build.
6. Before capacity or latency, independently hand-author/review realistic 2k and
   100k source-history recipes (single and grouped), preserving startup, proof,
   forward holds/gaps, NULL correlation, parameter laziness, scale and atomicity.
   Do not derive expectations by extending candidate results. Large-many-group
   recipes must test every window and complete exports, not just count rows.
7. Profile the first actual artifact before any optimization: native complete
   evaluation/serialization, worker response parse/projection, postMessage and
   complete UI publication. Report observed boundaries and sampling overhead.
   Worker <5ms and source-input+Evaluate to complete fresh aggregate-page DOM
   <16.7ms remain the budgets. Freeze the exact aggregate endpoint rather than
   inventing FCU sample/segment panels. Root must review hand cohorts, endpoint,
   cold/warm sample policy and independent functional proof, then issue a separate
   all-agent quiet GO. Preserve first failures/all raw samples, no unchanged retry,
   no weakened threshold or cached answer. No performance claim in this plan.
