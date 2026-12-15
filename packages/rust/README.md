# Native Rust and WebAssembly

`oba-rules` implements 16 canonical rules and 15 separately named pinned
Open-FDD source-profile rules, 28 separately bound APAR conditions, six distinct AHU
source screens, 17 AIRCx definitions, six economizer screens and three VPACC channels.
Cards compile into metadata; they do not generate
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

APAR uses `apar::evaluate(id, &input, &overrides, &binding)` with typed
`apar::AparInput` cells and a qualified binding matching `spec/apar-binding.schema.json`.
The unbound `evaluate` and streaming `RuleState` cannot infer that binding and
refuse APAR. Native normalization, concurrent clocks, role-local EWMA and
comparison arithmetic follow `oba-apar-table-v1`; APAR modes are not G36 states.
Only exact60-second links contribute duration; other spacings reset the sequence.
Default occupancy/mode/persistence delays first assess at90minutes and confirm
at150minutes for an initial stable applicable mode. Rule28 uses its separate
known-hour transition policy. Results expose the five common fields without
inventing a Source decimal summary or physical fault-duration validation.

`apar::transport::from_utc_tokens` validates ordered ASCII UTC RFC3339 text before
nanosecond-to-binary64 projection. It accepts T with Z or+00:00 and at most nine
fractional digits, rejecting ambiguous offsets/leap seconds and any projection
that changes original order or exact60-second classification. The raw numeric
API remains binary64 seconds. This transport is separate from Source's
microsecond codec. `run_apar` and `apar_utc_seconds` carry the same policy into
the browser; equipment labels retain their exact strings.

The CSV CLI accepts an explicit JSON hardware/context binding and optional
numeric override file:

```sh
cargo run -p oba-cli -- apar --rule apar.r25 --input observations.csv \
  --binding qualified-apar-binding.json --params overrides.json
```

These are educational screening references. The current conformance matrix
states per-language vector verification; it does not establish field accuracy.

The separate fixed six-screen AHU profile is exposed by
`oba_rules::screening_profile::evaluate_exact`, with `ScreeningInput`, canonical SI role
values, explicit parameters and the qualified screening binding. `evaluate_for_plot` adds
original-row plotting coordinates and refuses unsupported absolute binary64 clocks after
native validation; the exact API preserves the approved UTC-microsecond domain. Generic
`evaluate` and streaming APIs do not infer a screening binding.

The one-rule CLI preserves exact source clocks and all five source-contract fields:
`oba-cli screening --rule openfdd.ahu-ducthi --input input.csv --params params.json
--binding binding.json`. The CSV's equipment labels are literal strings. No proof provenance,
optional point binding or source-role alias is inferred. These source-screening results retain
retrospective SQL semantics and nullable decimal-string summaries; they are not commissioned
controls or a physical health guarantee.

VPACC uses the explicit commissioned batch API `vpacc::evaluate` or
`vpacc::evaluate_request(id, request_json)`. Requests retain original clocks, typed
cells, physical binding and channel calibration; availability precedes input access.
The CLI accepts `oba-cli vpacc --rule ID --request request.json`; WASM exposes
`run_vpacc(id, request_json)` returning the complete native JSON envelope. Generic
batch and streaming calls refuse this family. Rich results preserve signed S/T,
row reasons, exact elapsed-microsecond strings and crossing diagnostics. See
[the VPACC contract](../../spec/vpacc/README.md) for commissioning and clock limits.
