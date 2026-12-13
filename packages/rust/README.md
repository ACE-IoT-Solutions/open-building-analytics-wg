# Native Rust and WebAssembly

Workstream RS. `oba-rules` implements the three-rule educational slice with SI columnar inputs,
explicit missing values, streaming state and elapsed-time summaries. `oba-cli` reads golden-vector
CSVs and checks both batch and streaming Level2 outputs. `oba-wasm` exposes the same native kernels
to browsers with typed-array inputs and outputs. No dataframe or Python runtime is required.

```sh
cargo test --workspace
cargo clippy --workspace --all-targets -- -D warnings
cargo run -p oba-cli -- conformance --rules '*' --out conformance/results/rust.json
python scripts/check_rust_types.py --check
scripts/build-wasm.sh
```

The WebAssembly build uses wasm-pack0.15.1, matching the sibling explorer, and writes `web/pkg`.
State can be stepped one sample at a time and finalized repeatedly; finalization gives the last
sample no forward duration. Native inputs use Unix UTC seconds and `Option<f64>` columns. Browser
columns use `Float64Array` and NaN for missing data. See `contracts/runtime-api.md` for worker use.

Cards compile into metadata at build time; Cargo reruns the build script when they change. The
card metadata does not generate the handwritten predicates. Types for summary and series outputs
are generated with ts-rs. G36 source-review limitations remain visible in card metadata.

Batch columnar inputs must include every required role column, including when equipment is off
or there are no rows. An absent column is an input-shape error; a present column containing null
or NaN cells supplies unknown evidence. This matches the Python and SQL batch contracts.
Streaming `State::step(Sample)` treats an absent scalar role as unknown, preserving the distinction
between one missing observation and a malformed batch table.

The private window history stores only `(timestamp, scalar)` observations for these three rules;
it does not clone an owned role map for every measurement. The normalized previous scalar row is kept
for exact held-input timer events. Batch evaluation binds borrowed column slices once and feeds
the same private fold as the public streaming adapter; parameters are compiled once per run.
Batch output consumes its buffers, while public finalization keeps independent snapshots.
The fixed seven scalar slots and fan-proof threshold implement only the current three-rule slice;
unknown role or parameter bindings return errors. Additional rules require explicit bindings and
any required history generalization. Window retention is bounded by elapsed window width; output
series/timeline arrays still grow with the number of observations, so this is not an allocation-free
streaming API claim.
