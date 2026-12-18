# Private Rust stage instrumentation: proposal only

No Rust source, Cargo feature, native ABI, math or WASM artifact changes in this
checkpoint. The JS spans cannot decompose evaluate_owned into private Rust stages.
Historical a90 names/inlining and the recorded bank source do not establish a mean
bottleneck. The old135 integrity FAIL and seven-of-fourteen budget failures stand.

If the new JS boundaries still require native attribution, propose a separate
`szvav-diagnostic` feature disabled by default in oba-rules and oba-wasm. Normal
artifact builds must not enable it. Keep existing raw/owned APIs and result bytes.
A diagnostic-only bounded side channel contains span metadata, never outputs or
request contents; it is outside response schemas and cannot provide cached answers.

Coarse insertion sites in the current source, preserving every existing operation:

- unitary_szvav/owner.rs::evaluate_owned_result: existing ensure_available followed
  by evaluate_typed_candidate, then immutable owner construction. Observe these
  boundaries without removing repeated availability checks.
- unitary_szvav/strict.rs::parse, called inside admission::admit: distinguish strict
  parsing from the remaining ordered admission. Keep duplicate/kind/lexeme/error
  precedence exactly. Do not rewrite or memoize the parser/schema from this proposal.
- mod.rs::evaluate_typed_candidate: admission::admit followed by fold::evaluate.
  Observe complete fold including its typed output construction as one coarse span.
  Do not assign the span exclusively to bank/mean/predicate work or move computations.
- owner.rs::snapshot_json/export_json: existing serde serialization, observed apart
  from complete evaluation. JS boundary conversion remains in the outer public span.

Use one pair per coarse call, not per row/cell/segment, to bound overhead. Hooks must
record exceptional exits too and remain unable to throw into scientific execution.
On wasm32 browser time requires an explicit diagnostic clock/marker import; std
Instant must not be assumed supported. Its exact API/dependency design needs review
before implementation. A small diagnostic-only wasm-bindgen marker import could
emit common Chrome trace marks; it introduces FFI/optimizer barriers and changes
compiled sections. Never claim this binary has shipping-body identity or substitute
its CPU profile for the shipping artifact. Inclusive spans/nested samples are not
exclusive CPU and cannot be added or have overhead subtracted to claim acceptance.

Before profiling, independently verify normal-feature-off behavior and the feature-on
full native253 envelopes/36 large full expectations, complete windows/export bytes,
Unicode/kind/Proxy/priority guards and the frozen full2k source cohorts. Keep clock,
mean, bank, counter, summary, branch/order, JSON numeric kind and signed-zero output
byte-identical. Preserve first failures. Review the actual source diff, artifact and
name-map identity separately. Then obtain a new quiet lease for one diagnostic run.
No optimization, threshold change, authority regeneration or formal retry is approved
by this proposal. Existing5ms/16.7ms criteria and all original samples remain intact.
