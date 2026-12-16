# Frozen Rust schedule/runtime adoption

This change adopts the handwritten four-rule candidate from commit
`c932148f87e5a95238b150687380549461c01eea` under
`oba_rules::schedule_runtime`. These are educational reference screening rules,
not commissioned controls. This adoption does not promote catalog capability.
The four accompanying metadata cards remain draft and all six implementations
remain `not_implemented` until a separate reviewed admission.

`evaluate_request(canonical_id, raw_json)` calls ordinary `require_native` before
JSON decode, then requires the exact card `pipeline.scheduleRuntime` profile and
source ID. After complete source admission, the payload rule must match the
selected canonical rule. Public typed source-execution errors receive the same
generic message and empty path as the frozen executable envelope. Generic batch, streaming and legacy core entry points
reject this family before accessing input data. The CLI JSONL route checks
availability before reading stdin or opening a request path.

The six frozen scientific module files differ only in crate namespace and
compile-time scalar-data paths. The original decoder and scientific tests are
extracted from the frozen executable with namespace/import adaptations. The
`affinity.py` script checks these mechanical changes after Rust formatting;
scalar data and the three original license notices remain byte-identical.
PostgreSQL NUMERIC scale, operation order, C99 hexadecimal conversion, ordinary
JSON object kinds and history/parameter/string underflow distinctions are retained.
The production dependency remains serde_json 1.0.145; the frozen executable used
1.0.149. The adopted version is independently replayed under the production pin.

The independent authority is the source-only PostgreSQL 17.12 packet, including
its additive original28 trace supplement at `d11eec0e41c3244d7842fabae3f253d2c6bdcdff`.
No native output defines an expectation. `replay.py` compares all 395 successful
full traces and summaries and all 130 adapter refusals, using exact binary64
comparisons including signed zero. The positive proof uses an external physical
four-card metadata overlay, restored after compilation; no production bypass or
capability toggle is shipped. Separate physical 116-card NIM tests establish
availability-before-poison and availability-before-file/stdin precedence.

First failures are retained. Initial formatting needed correction; extracted
tests initially needed a parent import. Strict clippy exposed only the two
inherited precedence/nonminimal-bool classes. A first WASM attempt used rustup's
`1.85` alias (actually 1.85.1), which lacks that target; exact 1.85.0 has the target.
The first new replay comparator reported 521/525 because its Python JSON reader
accepted bare NaN and expected a rule echo; the CLI correctly returned null for
strict-JSON refusal. Fixing only that reader yielded 525/525, with the original
outputs and first comparison retained.

Validation covers exact Rust 1.85.0 offline workspace tests and WASM target check,
standalone crate archive verification, scoped native replay, source affinity,
Ruff/types, authored-file length, and native conformance. Strict clippy remains
blocked by the two preexisting classes; command-line allowances for those two
classes establish no additional lint findings. Evidence receipts record actual
commands, first failures, final outcomes and archive hashes. Root integration owns
metadata, source qualification, schema, conformance registry and matrix changes.

The final [receipt](receipt.json), [source affinity](source-affinity.json), and
[verification archive](_generated/verification.tar.gz) preserve the detailed
results. Exact 1.85.0 workspace validation passes 230 tests; original-catalog native
conformance passes 2880/2880. The scoped positive replay passes 525/525 and the
selected-source mismatch control refuses a foreign valid request. Two later
orchestration checks used a renamed fixture path and a concurrently refreshed
base-catalog executable; those unsuccessful attempts are also retained. The
corrected controls passed without changing native source or expected values.
