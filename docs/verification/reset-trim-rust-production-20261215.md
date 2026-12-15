# RESET/TRIM Rust production port, before source-card admission

This branch ports the independently frozen handwritten Rust RESET/TRIM candidate
into `oba-rules`, `oba-cli`, and `oba-wasm`. These rules are educational reference
screening logic, not commissioned controls. This is implementation and regression
evidence; it does not admit cards, establish physical bindings, advertise a native
capability, or establish pandas equivalence.

Base: `59a1723b`. Private Rust candidate commit:
`64f4b504322b2af11611205276b3fdbaf88b68ad`.
Its unchanged `FREEZE.json` SHA256 is
`349f68e3203a7657b81001d11675467e801144628d6e0cb9353500789db8f560`.
All frozen file hashes were rechecked and matched; the private worktree stayed clean.
The Python candidate was not inspected.

## Scope and preserved computation

The public API is `reset_trim::evaluate_request(id, &str) -> Result<Value, Error>`.
`oba-cli reset-trim --rule ID --request PATH` and WASM `run_reset_trim` carry raw
JSON strings. Availability is checked before parsing strings, decoding JavaScript
values, or opening request paths. Owned IDs are `openfdd.reset-1` and
`openfdd.trim-1`. Both remain `not_implemented`: their cards are absent from the
base catalog. No pipeline metadata contract was invented. Card admission, capability
metadata, isolated package success-path proof and shared conformance vectors remain
separate work.

The native arithmetic body, from equipment grouping through the full response,
is byte-identical to the frozen candidate. `clock.rs` and `numeric.rs` are
byte-identical; `float.rs` changes only its `Error` import. The kernel entry point
is split after admission so the public rule selector can be checked before
scientific execution. No scientific operation, guard, threshold, timer, scale,
summary text or SQLSTATE changed.

Production admission has two explicit changes:

1. Module imports are rehomed, and raw ingress supplies local insertion-order
   sidecars for parameter names and each history row's role names. The ABI's
   "Source renderer error precedence" paragraph requires override insertion order;
   its row-validation phase also requires role insertion order. Alias normalization
   removes the old alias, retains an existing new name's position, and appends a
   synthesized new name only when absent. Duplicate JSON names retain first
   position and last value, matching the frozen JSON parser. `serde_json`'s
   `raw_value` API supplies raw fragments; it changes no other profile's object
   iteration. `preserve_order` is **not** enabled, and Cargo.lock is unchanged.
2. The separate post-freeze shape overlay points exact-key-set failures at the
   containing object: `""` or `/history/i`. All other error codes, pointers and
   phase order are retained. Four explicit missing/extra-key controls cover this
   clarification. Original private observations and freezes are preserved.

Generic batch, streaming, legacy `core::State`, Source and browser transports
reject the dedicated family before examining inputs. Rust, CLI and real Node/WASM
controls verify unavailable-family ownership. The WASM test passes hostile proxies
and checks that their property access traps are never reached.

The existing CLI source-identity unit test is mechanically extracted to its own
file to keep `main.rs` below 500 lines. No existing test assertions changed.

## Authority and evidence

The source-only execution packet inventory SHA256 is
`5d19a667dd6f2d7c489f473282f735c944ee7497ddf55e9586f9031b034048a8`.
It pins Open-FDD intake `e75c9d7be19bb030a7c84059e1121e35b52fe198` and
PostgreSQL 17.12 `702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85`.
Exact MIT and PostgreSQL terms accompany the module under
`packages/rust/crates/oba-rules/src/reset_trim/licenses/`.

The shape clarification SHA256 is
`994cfbff16fd999789967c6f69c91b73170f70faec25584dec74164f8700d367`.
Trace-number, execution-citation and PostgreSQL license overlays are preserved
alongside it. The citation erratum names `pg-execution-source-pins.json`; original
witness filenames and hashes remain unchanged.

The first native replay input-freeze SHA256 is
`110fbb8e70163f4b39b3992bcdb64e7220029c1c717b5d6906c2dbc92e062ba0`.
Its exact requests and expected full responses are copied as 70-line JSONL fixture
files: the original 58 hand cases plus 12 source-execution hand cases. Original
first-run Rust responses and comparison are preserved losslessly. The independent
peer's 160 API controls and 14 raw-transport controls are separately copied as
compact JSONL, preserving member order and every expected value. Comparisons cover
complete response objects, including exact summary strings/null and error
envelopes. Trace JSON numbers compare by correctly rounded binary64 bits, as the
trace clarification requires.

These are internal success-path checks with catalog availability intentionally
bypassed. They are not public capability or package-admission tests. Separate
public tests verify the actual unavailable behavior.

The evidence directory's `preserved-manifest.json` records original and compressed
SHA256 hashes for lossless gzip snapshots, including first failures. These are
generated historical evidence, not authored source; gzip keeps large raw logs and
observations intact without exceeding the authored-source line limit.
`fixture-manifest.json` pins the generated fixture copies. No expected result was
changed to fit this port.

## Validation

All Rust commands selected actual Rust 1.85.0 binaries, including `RUSTC`,
`RUSTDOC`, and the first directory in `PATH`:

```sh
export CARGO_HOME=/tmp/oba-fc06-cargo-cache
export PATH="$HOME/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin:$PATH"
export RUSTC="$HOME/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin/rustc"
export RUSTDOC="$HOME/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin/rustdoc"
cargo fmt --all -- --check
cargo clippy --workspace --all-targets --offline --locked -- -D warnings
cargo clippy --workspace --all-targets --offline --locked -- \
  -D warnings -A clippy::precedence -A clippy::nonminimal_bool
cargo test --workspace --offline --locked
python3 scripts/check_rust_types.py --check
cargo run -p oba-cli --offline --locked -- conformance --out /tmp/rust-report.json
cargo check -p oba-wasm --target wasm32-unknown-unknown --offline --locked
cargo build -p oba-wasm --target wasm32-unknown-unknown --offline --locked
```

Results: formatting passed; full workspace tests passed (167 tests); all 70 frozen
responses and 174 independent API/transport controls passed; existing catalog
conformance passed 2737/2737; generated Rust TypeScript declarations matched;
wasm32 check and build passed. The final raw-entry-point test refinement was
rechecked with all 18 RESET/TRIM unit tests and the public ownership integration
test. Node/WASM ownership passed using cached `wasm-bindgen 0.2.130`:

```sh
wasm-bindgen target/wasm32-unknown-unknown/debug/oba_wasm.wasm \
  --target nodejs --out-dir /tmp/reset-trim-wasm
node packages/rust/crates/oba-wasm/tests/reset_trim.cjs /tmp/reset-trim-wasm/oba_wasm.js
```

Strict clippy still fails only the two inherited classes at
`openfdd_profile/numeric.rs:301` and `classifier/config.rs:42`. The scoped command
passes, and no source-level lint suppression was added for them. The initial
strict run additionally caught a new useless reexport lint attribute; it was
removed. An abandoned global `preserve_order` attempt failed the existing catalog
test's map iteration comparison. That feature and its dependency lock changes
were reverted; the catalog test remains unchanged. The first local-ingress run
then exposed test-harness reserialization that discarded original request order;
the harness now reads raw fragments. Original fixtures and expectations stayed
unchanged. Every failure log remains in the generated preservation manifest.

No source engine was executed, no public card capability or shared vector was
changed, and no network mutation or publication was performed.
