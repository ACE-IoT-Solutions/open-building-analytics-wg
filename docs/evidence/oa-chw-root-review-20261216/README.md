# OA and private CHW integration review

At integration source `1d39df7e1e6cfcf3eb75ed3fcd5ec0de52cdd1cc`, ten affected
Python/conformance suites passed **181 tests**, with no failures or skips.
The [actual log](combined-targeted.log), [JUnit](combined-targeted.junit.xml)
and [command, hashes and scope](combined-targeted-receipt.json) retain the run.
This is combined regression evidence, not a replacement for full native quality
or current-source global/profile report execution.

The [OA artifact review](oa-positive.json) independently rereads all 466 retained
member hashes of the first actual browser-batch WASM build at source `f95a754c`.
It compares 106 original request/expected pairs and all 212 complete actual native
responses against the pinned 101 aggregate cases and five public NUL controls,
through both byte and string ingress. Sixteen native guard envelopes match;
the actual driver records 18 guards, including two generic-route refusals, with
zero poison getter hits. The two generic refusal texts also retain
`not_implemented`. Detached and out-of-bounds byte arrays, revoked proxies and
lone UTF16 units preserve native refusal behavior.

The actual shipping WASM is
`81709ceab5aad0693de8b9113735236ca583bf66e6d0bbe44eda58cb027004fe`:
4,221,754 bytes, or 949,563 gzip bytes. Rust 1.85, wasm-pack 0.15.1 and locked
offline resolution produced it in an exclusive output directory. Its complete
package, used pre-bindgen binary, tools, first logs and native responses remain
under `/tmp/oba-oa1-browser-first-qualification-20261216`. This review does not
claim installed-package, actual-worker/browser, physical-negative, timing or
later final-source qualification; those lanes require their own receipts.

The [private CHW review](chw-private.json) independently checks every safe member
and hash in the 658-member [native evidence archive](../chw1-private-native-20261216/README.md).
It links all 67 fixture observations directly to the two original PostgreSQL
archives and compares 134 complete Python/Rust response bodies, including exact
decimal strings, group sets and the three source SQLSTATE failures. All seven
scoped quality stages exited zero. A Root comparer initially assumed identical
outer observer metadata for both languages; inspecting the saved Rust boolean
and Python hash fields corrected that assumption offline. Scientific envelopes
matched, and no evaluator, source output or expectation was replayed or edited.

CHW remains private and unregistered. The Rust candidate is compiled only in
crate tests; the Python candidate has no public dispatcher. No global card,
schema or capability was promoted. OA retains separate aggregate-only Level 1
capabilities; all global OA implementations remain unavailable. Stale saved
reports are preserved and still need fresh actual runs. The full six-workplan
goal and remaining languages, catalog, content, release and performance work
remain incomplete. These are educational screening references requiring
independent commissioning and field validation.
