# SZVAV complete-result browser baseline

The named WASM APIs select `oba-unitary-szvav-json-v1` implicitly:
`preflight_unitary_szvav`, `run_unitary_szvav`,
`evaluate_unitary_szvav_owned`, and `UnitarySzvavResult`.
No request field or native profile argument is added. Global capabilities and
legacy/shared-policy obligations remain separate from this derived-only profile.
These are educational reference screening examples, not commissioned controls.

The additive core `SzvavResultOwner` evaluates the unchanged complete native
request and holds its immutable full `serde_json::Value`. The original raw API
continues to return that same complete graph. Owner export serializes it lazily
with the same native map ordering and number representation. No answer cache,
truncation, generated evaluator or alternative state classifier is introduced.
This is a correctness baseline; complete Value construction performance is unproven.

`snapshot_json()` borrows metadata, summary, the first 200 observations and the
first 200 real held/control segments. Observation records expose every native
trace field, the three truth arrays and all dynamic processed-mean records;
segment records retain every native member. `window_json(section, start)` reads
at most 200 records. Indices must be finite nonnegative safe integers; negative
zero is retained in page metadata, and out-of-range indices are clamped only
for slicing before narrowing on wasm32. Bad direct reads do not mutate the owner.
The browser can reach every original index and export the complete result.

Availability and exact physical-card validation precede payload conversion.
Non-string and literal unpaired UTF-16 inputs receive the source strict-JSON
refusal without lossy replacement; escaped JSON units remain original native
input. The native JS well-formedness scan has a built-in and fallback path.
Original JSON numeric lexemes reach Rust unchanged. Local files use fatal UTF-8
decoding, retaining valid BOMs and code points without repairing invalid bytes.

The worker alone owns the native handle and original request string. It decodes
native JSON string exceptions and forwards their exact envelope in `nativeJson`.
An unknown RPC `profileId` produces a separately labelled `rpc_profile` error,
not a fabricated native wire refusal. Every RPC error releases the current
owner, including a stale token A read while B is current. Clear, boot, failed
setup and termination also release it. Read-only direct owner errors remain
nonmutating. UI revision guards prevent old evaluation, paging or export replies
from becoming current after edit, Clear, contract selection or hash-route change.
