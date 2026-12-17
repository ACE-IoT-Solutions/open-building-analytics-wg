# OA-1 browser aggregate source checkpoint

Base `e5df372e642db771ae3313fa065e90644f33ad31`, branch
`workplan/oa1-browser-aggregate-20261216` in the existing primary checkout. This
batch adds transport and teaching presentation only. The qualified
`oba_rules::minimum_oa::evaluate_raw` body, 1,251 authority inputs, 101 independent
envelopes, cards, registry, schema and all global capability declarations remain
unchanged. No evaluator, WASM build, worker/browser campaign or timing has run.

## Native API and representation

Two additive WASM exports:

- `preflight_minimum_oa(id: JsValue) -> String`: `{}` or the complete native
  aggregate-profile refusal envelope.
- `run_minimum_oa(id: JsValue, request: JsValue) -> String`: the complete native
  aggregate or refusal envelope. Request is a primitive JS string or actual
  Uint8Array; other kinds select the unchanged native strict-JSON refusal.

Uncoerced JS values avoid selector/payload `toString` hooks. Existing native
preflight on the fixed rule first establishes physical availability; then the
uncoerced selector is checked by the same native preflight. Only afterward does
the wrapper touch request content. This deliberately repeats the immutable gate
rather than adding a new core gate API/cache or altering admission priorities.
`evaluate_raw` retains its own final preflight. No speed claim follows.

Byte ingress uses the intrinsic typed-array brand getter and an owned Uint8Array
copy before Rust conversion. It avoids caller length/iterator/species getters
and proxy prototype inspection; other numeric typed arrays are not coerced into
bytes. Brand/copy host failures, including detached or out-of-bounds resizable
views, select the existing native strict-JSON refusal after preflight rather than
escaping as JavaScript exceptions. Strings undergo a UTF16 well-formedness scan BEFORE
wasm-bindgen's lossy conversion. Literal lone surrogates yield the original
`strict_json` envelope; escaped surrogate text still reaches the native parser.
NUL and all valid codepoints/number lexemes are retained. No request is decoded
with JSON.parse/stringify, mapped to JS numeric columns, normalized or repaired.

The aggregate has constant shape and exact decimal strings, so it needs neither
SZVAV's full-history typed owner nor paging. Native allocations are released on
return; only original request and complete result text are retained by a worker.
Generic WASM run/run_source still encounter global NIM first; an exact OA batch
guard also prevents payload access if a physical negative falsely declares a
global implementation. Other selectors/families are unchanged.

## Worker and interface

`minimumOA.worker.ts` selects the exact aggregate profile in a separate RPC
namespace. Boot/preflight precedes payload reads/copies. Evaluate releases the
previous result; tokens identify a worker session; clear, close and every RPC
error invalidate current ownership. A scientific refusal remains a complete
native result. A wrong-kind host payload returns that native envelope with a
null token, since no original request bytes can be invented for export. Unknown
RPC profiles remain protocol errors, distinct from native diagnostics.

Runtime invalidation terminates the actual worker, rejects every pending call
and clears presentation even if the error belongs to an older/unknown response
ID. The UI drops that engine; only a new explicit user action creates/preflights
a replacement, with no automatic retry or evaluation. Failed sends also terminate
the owner; closed workers cannot later invalidate a replacement. The source-only
fake-worker tests exercise these ownership mechanics, never native science.

The worker copies incoming bytes once before evaluating/retaining them, so
external shared buffers cannot subsequently alter exported requests. Export
returns retained request and native result verbatim. No response is reencoded
for download. A literal JS string containing an unmatched UTF16 unit has no
UTF8 representation: its exact native refusal remains visible, but a request
download refuses rather than using Blob's replacement encoding.

`MinimumOAWorkspace` is separate from generic examples and derived SZVAV. Its
metadata guard requires exact OA capability identities/path/manifest/Level1 and
all six global NIM declarations. User-initiated example loading, case selection
and file reading first boot the real native profile; an unavailable/bad compiled
card cannot open request content. No worker starts on page render. Uploaded
bytes are retained even when fatal UTF8 display decoding fails; editing the text
explicitly replaces those bytes with the new literal string. Revision guards
prevent late fetches/results/downloads from becoming current after edits/clear.

Presentation shows five original aggregate fields, NULL/no-group outcomes and
the complete native refusal/response JSON. Decimal strings are displayed without
rounding or arithmetic. There are no per-row fault bands, health badges or
inferred commissioning claims. Global implementation/evidence remains separate.
Request/response and all original case/request/expected downloads are explicit.

`minimum_oa_presentation.py` validates the closed original membership and copies
303 original files byte-for-byte, plus a metadata-only index with source paths,
hashes, kinds and safe local links. It generates no expected values. Existing
catalog-asset ownership handles later cleanup. Browser request fetches verify
their original SHA256. The exact minimumOA worker alone is added to the existing
WASM-import boundary allowlist; no numerical boundary rule is relaxed.

## Source checks and limits

Source tests are written but unexecuted: full303-byte publication/closed101
membership; exact capability/foreign-type/Level/stateScope rejection; all101
original response display shapes; safe index membership/URLs; unpaired UTF16
versus valid pair/NUL distinctions. These are metadata/presentation mechanics,
not native conformance. Scoped Prettier/Ruff/rustfmt parsed/formatted authored
source only. All authored modules remain under500 lines. Existing old pkg has no
new exports/types: full typecheck/build is deliberately pending the real WASM.

The unexecuted direct driver is `scripts/minimum_oa_wasm/consumer.mjs`. It has an
exclusive output directory and immutable101 manifest plus five preexisting NUL
controls. On a later approved positive artifact it compares both byte/string
routes (212 full bodies), preserving original request/expected bytes and every
native response. Physical negative modes compare unavailable envelopes, never
credit science. It also freezes 18 boundary guards for selector/payload getters,
UTF16/UTF8/NUL/wrong kinds and generic refusal; negative-card generic checks assert
refusal/preaccess only, retaining their actual error text. Whole pkg closure is
hashed before/after. No driver has run and no synthetic result is credited.

## Proposed final correctness qualification: requires Root source review

1. Freeze the approved combined source head and current native/source metadata.
   Preserve all source/expected pins, first failures and current artifacts.
   Refresh applicable actual Rust global3405, SZ profile253 and OA profile101
   reports; validate every existing report's exact current digest before matrix
   generation. Other languages are rerun only if their actual input digest changes.
   Installed-current OA101 is still a required independent route; prior package
   evidence is a bounded baseline, not a new current-package pass.
2. Build ONE new positive combined shipping WASM with Rust1.85.0,
   wasm-pack0.15.1, actual pinned wasm-bindgen/wasm-opt and locked offline
   resolution, into exclusive
   `/tmp/oba-oa1-browser-first-qualification-20261216/pkg`, using an owned target
   and recorded cache/toolchain. Do not use build-wasm.sh unchanged: it selects
   stable and overwrites primary web/pkg. No new Git worktree.
3. Preserve primary pkg as an exact owned preimage before any approved temporary
   alias to the new external pkg. Build the actual web source with Vite output
   directed to the exclusive proof dist, never primary web/dist. Preserve generated
   preimages before content generation and retain only exact owned changes.
   Root must approve this later alias/build step. Primary user4173 and retained
   4337/4354/4355 assets/servers remain untouched.
4. Run the reviewed direct consumer once in positive mode, with source/pkg/output
   arguments recorded. Independently compare all101 complete envelopes, five
   original public NUL cases and each transport guard. Reuse the already frozen57
   source extras with exactly41full/16partial scope if Root includes that lane.
   Record complete native outputs and original pins; stop genuine mismatches.
5. Physical NIM/bad-card proof requires actual compiled physical metadata; it
   cannot be obtained by changing a JS flag. Request separate authorization for
   nonshipping ordinary-file-stage negative builds using the reviewed14 mutation
   definitions, including the original NIM triple and genuine build refusals.
   Preserve each first artifact/log, assert priority before payload access, and
   never call a failed build a runnable pass. Leave the positive pkg immutable.
6. After an unused-endpoint check, propose isolated HTTP4362 (not allocated yet).
   Freeze index/main/worker/WASM observed bytes. Prove actual worker both-ingress101,
   complete refusals, exact request/response/case downloads, native preflight
   before case/file access, wrong RPC profile, stale-token/error invalidation,
   edits/clear/unmount/remount, UTF16/UTF8/NUL/Unicode and accessibility/keyboard
   flow. Preserve old351c native277/36/lifecycle compatibility and existing browser
   checks against unchanged independent inputs; no expected regeneration.
7. Preserve one full pkg/dist/proof archive with a safe exact member ledger,
   source/binary/input pins, first failures and Root/peer review. Shipping source
   and later evidence-only HEAD must be distinguished. No performance/timing,
   deployment, publication or availability promotion is authorized here.

Primary retained pkg/dist are actually `86b0d2f262d29270a63e75fbdf81412781672c6a4594fc250cc20695cdd983a7`
(422367-byte WASM), not351c. Their6/3317-file inventories are external under
`/tmp/oba-oa1-browser-source-checkpoint-20261216`. The separate qualified351c
baseline is preserved at
`/tmp/oba-szvav-direct-role-handles-wasm-proof-20261216/positive/pkg`, WASM
`351c7e46756c610b9bc7f4b93bc01a3b44b5b9033f722cd140142bf27cf07706`.
It supplies bounded compatibility evidence for its existing APIs, not prior OA
browser execution. No artifact aliases, servers or generated outputs changed in
this source checkpoint.
