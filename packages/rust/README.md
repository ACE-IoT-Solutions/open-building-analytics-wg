# Native Rust and WebAssembly

`oba-rules` implements 16 canonical rules and 15 separately named pinned
Open-FDD source-profile rules. Cards compile into metadata; they do not generate
the handwritten native predicates. No dataframe, Python or SQL runtime is used.

```sh
cargo test --workspace
cargo clippy --workspace --all-targets -- -D warnings
cargo run -p oba-cli -- conformance --rules '*' --out conformance/results/rust.json
python scripts/check_rust_types.py --check
scripts/build-wasm.sh
```

Canonical batch and streaming APIs retain SI inputs, explicit missing values,
held-input timer events and elapsed summaries. `RuleState` keeps bounded window
banks; full output series and timelines still grow with observation count.
Every required column must exist even for empty/off batches. A present null cell
supplies unknown evidence; an absent column is a shape error.

The separate `openfdd-postgres-16b34032-v1` profile is retrospective and batch-only.
`source_profile::evaluate_source_input` accepts original UTC text or exact
microsecond clocks and preserves JSON cell types at the typed boundary. Ordinary
`evaluate` accepts its documented uniquely reconstructable binary64 clock subset.
Source streaming is refused explicitly. Results add exact nullable `sourceSummary`
strings and captured `sourceExecution` evidence; canonical JSON fields stay exact.
These rules preserve the pinned source's row windows, CASE fallbacks and summary
semantics; they are not interchangeable with the canonical rules.

WebAssembly retains typed arrays for numeric series and canonical inputs. Source
metadata/evidence crosses the bridge as native JSON text parsed by JavaScript,
so arbitrary-precision JSON numbers never leak serde's private number-token
objects. Source UTC text is validated before floating conversion; nonzero
sub-microsecond precision, invalid calendars and ambiguous coordinates are
refused. This browser subset does not narrow the native text/microsecond API.

`serde_json` arbitrary-precision and float-roundtrip features are intentional:
typed oversized numbers, ignored fields and finite canonical values retain the
reviewed ingress contract. The native source numeric codec preserves PostgreSQL
literal routes and decimal scale without executing PostgreSQL. Source capabilities
in other languages remain governed by their own actual implementations/evidence.
