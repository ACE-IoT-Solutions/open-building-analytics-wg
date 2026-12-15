# Private source-derived verification

Performed only after Root explicitly released the browser timing quiet window.
Pinned Rust toolchain: `/Users/acedrew/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin`.
Cargo, rustc and rustdoc are all from this toolchain; no Homebrew driver was used.
Offline dependency cache: `/tmp/oba-fc06-cargo-cache`; Cargo.lock pins resolution.

Passed: cargo fmt --check; cargo clippy --offline --all-targets -- -D warnings;
cargo test --offline --locked (9 independent source-derived experiments);
cargo build --offline --locked. `validate.sh` reproduces these checks.
All authored Rust modules are under 500 lines after formatting. Approved primitive
copies remain byte-identical to their approved source packet versions.

The own experiments cover strict current-observation crossings and endpoint hold,
cold-zone sign and channel repair, forced-open branch readiness, atomic arithmetic
failure with retained current facts, parameter/structural admission precedence,
source-clarified headers and thermal pair, full-calendar fractional clock and gaps,
numeric overflow/underflow/syntax, and exhaustive positive-coverage reporting.
Three additional original JSONL probes checked unknown ID before overflow,
structural omission before deferred overflow, and syntax-NaN refusal.

No held histories, expected arrays, hand-authority data, old or sibling candidate,
repository evaluator, test or reviewer implementation was accessed. No independent
held conformance replay or commissioned control validation has occurred. Actual
native schema was inspected from the approved packet; Python jsonschema is absent
in the system interpreter, so no external JSON Schema validator was run here.
The frozen binary is supplied for Root's separate schema and held-data replay.
