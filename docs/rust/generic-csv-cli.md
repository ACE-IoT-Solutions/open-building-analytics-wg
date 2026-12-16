# Generic SI CSV runner

`oba-cli run --rule g36.mzvav.fc01 --input data.csv --map mapping.json`
prints the native evaluator's JSON output. These rules are educational reference screening
logic, not commissioned controls.

The mapping file is an object with these fields:

```json
{
  "unitSystem": "SI",
  "columns": {
    "timestamp_utc": "Time",
    "discharge_air_static_pressure": "Duct pressure",
    "discharge_air_static_pressure_setpoint": "Pressure target",
    "supply_fan_speed_command": "Fan command",
    "supply_fan_on": "Fan status"
  },
  "params": { "smoothingSeconds": 0, "confirmationSeconds": 120 }
}
```

`columns` maps canonical names to exact source CSV headers. Include every role required by
the selected rule. The example illustrates the mapping shape; consult the card for its complete
role set. `timestamp_utc` is required and contains UTC RFC 3339 timestamps. CSV headers must be
unique and nonempty; rows must match their width. Unmapped source columns are ignored. A source
column cannot be reused for two canonical roles. Unknown mapping fields and duplicate decoded keys at any object depth are rejected.

`unitSystem: "SI"` declares that values already use the published canonical role units in
`spec/roles/oba-roles.json` and the selected profile. This includes °C, Pa, m³/s and percent
on a 0–100 scale where specified. The adapter renames columns; it does not convert units or
infer equipment scope. Convert source values before invoking it. `params` is optional and is
passed directly to the native evaluator; profile-specific cadence parameters belong there.

Core G36 MZVAV and sensor rules, native Open-FDD source profiles, APAR and the six source
screening profiles use their existing native evaluators. APAR and source screening require
`binding`, containing exactly the binding object accepted by the corresponding family command.
Original clock tokens and equipment labels survive renaming. Missing or invalid numeric cells
retain each family's existing transport and evaluator semantics.

Native availability is checked before either file is read. A generic mapping cannot admit a
profile whose catalog status is `not_implemented`. Schedule runtime, RESET/TRIM, VPACC, AIRCx and economizer
screening use structured request/provenance contracts and are explicitly refused before file
access; use their existing `schedule-runtime`, `reset-trim`, `vpacc`, `aircx` or `economizer` command with `--request`.
This CSV interface does not claim all-family coverage.

The CLI regression test renames the existing FC01 `boundary-fan` CSV and compares its output
with that vector's hand-derived expected result. Adapter tests cover malformed mappings, CSV
shape and pre-file unavailable-rule refusal; they introduce no scientific expected values.

## Verification on 2026-12-16

Rust 1.85 offline verification used `CARGO_HOME=/tmp/oba-fc06-cargo-cache` and an isolated
`CARGO_TARGET_DIR=/tmp/oba-generic-cli-target`:

- `cargo +1.85 fmt -p oba-cli --check`: passed.
- `cargo +1.85 test -p oba-cli --offline`: 23 tests passed.
- `cargo +1.85 clippy -p oba-cli --all-targets --offline -- -D warnings`: passed.
- `oba-cli conformance --rules '*' --out /tmp/oba-generic-cli-conformance.json`: 2880/2880 passed.
- `git diff --check`: passed.

The initial strict Clippy invocation failed on preexisting `clippy::precedence` in
`oba-rules/src/openfdd_profile/numeric.rs:301` and `clippy::nonminimal_bool` in
`oba-rules/src/classifier/config.rs:42`. Equivalent parenthesization and `is_none_or`
expressions from the integration checkpoint were applied separately; no lint allowances
were introduced. The successful full Clippy check followed those corrections.

## Independent review corrections

Review found that the shared JSON decoder intentionally keeps the last duplicate
object value. This mapping interface now rejects duplicate decoded keys at every
object depth, including escaped aliases and objects nested in arrays, before
opening the CSV. The CLI-only validator inspects RawValue containers, then passes
original bytes to the existing kind-preserving decoder; numeric tokens are unchanged.
The shared decoder policy is unchanged. A schedule-runtime structured-input guard
also covers the later 116-card integration tree.

Corrected Rust 1.85 CLI tests, strict Clippy, formatting and conformance passed.
The duplicate-key regression exercises the actual command with a missing CSV;
its duplicate-key error therefore establishes refusal priority.
