# VPACC Rust production integration receipt

The private, independently handwritten source-only Rust candidate was frozen at
`f7c0422f3a40c87506039cc5e81d303d2c94d533` before held histories were disclosed.
Its manifest SHA256 is
`9ea7b83a1ba78886cd7da4167d64e3d53e96a9c4e0399fb9eb735c1066934ae5`.
The source packet manifest SHA256 is
`783a94a40585c59304947e36b76fb2ecdf51d37ae4b84a2c69c118263378962e`;
the identity, admission and text clarification pins remain in that frozen manifest.
Root separately reported the first complete independent held replay and schema
verification passing all 85 histories before this production integration began.

`parity.json` records exact hashes for the production import rehoming. The frozen
admission/config/evaluation modules differ only in imports (`crate` to the VPACC
parent module); channel arithmetic, operation order, admission order, reasons,
resets, summaries and diagnostics are unchanged. Approved clock/error/rational
primitives and the nine original small unit experiments remain byte-identical.
No shared Python numerical implementation is used.

The production public API is `oba_rules::vpacc::evaluate(id, frame, params,
binding) -> Result<Value, VpaccError>`. `evaluate_request(id, request_json)` keeps
JSON number tokens until their owned phase. Both check fixed ID and the selected
card's native availability before input access. CLI `vpacc --rule ID --request
JSON` checks availability before request-path lookup and file access. WASM
`run_vpacc(id, requestJsValue)` checks availability before reading the JsValue and
returns the rich native envelope as a JSON string. Generic Rust evaluation,
streaming construction and generic WASM run/run_source reject VPACC as batch only.

Validation used explicit rustc/rustdoc/Cargo 1.85.0 from rustup, offline with
`CARGO_HOME=/tmp/oba-fc06-cargo-cache`. Before card admission, the complete Rust
workspace test suite passed; actual WASM NIM and unknown-ID probes observed zero
Proxy getter/ownKeys accesses. After Root admitted the three cards and rebuilt
the crate-local metadata bundle, all ten VPACC unit tests and the public CLI
integration test passed. Actual public CLI and WASM routes each replayed all 85
unchanged rich expectations with exact types/keys/arrays and binary64 comparisons,
including signed zero. Public WASM generic-route probes again observed zero
caller accesses before the batch-only refusal. `public-replay.json` pins these
captures and their original request/expectation files.

`cargo fmt --all --check` passed. Strict workspace clippy was attempted first and
reported only the preexisting precedence warning at openfdd_profile/numeric.rs:301
and nonminimal_bool warning at classifier/config.rs:42. Repeating workspace
clippy/all-targets with exactly those two lint classes allowed passed. Authored
VPACC Rust modules are under 500 lines. A pinned wasm-pack 0.15.1 build for Node
passed on the same Rust 1.85 toolchain; no browser or learning-portal activation is
claimed here. Root owns native conformance dispatch, current card admission,
provenance and final repository-wide acceptance.

These rules are educational reference screening logic, not commissioned controls
or certificates of health/compliance. Passing replay provides regression evidence
for the pinned histories; it does not establish building performance accuracy.
