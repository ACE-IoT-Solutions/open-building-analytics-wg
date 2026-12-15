# Prepared APAR numeric inputs

The retained-input CI at `fa814d2c` passed 148 browser tests but failed its unchanged 5 ms p95 budget. The attached original artifact records four failing rules (r08, r12, r18, r21), with medians from 2.1 to 4.6 ms across all 28 rules.

`serde_json` arbitrary-precision numbers retain decimal text. Repeated numerical reads parsed that same text during every complete fold. The immutable prepared input now decodes finite numeric cells once with the existing decoder. Each request still resolves its current parameters and binding, validates the original clock/columns/equipment, and evaluates every row through the same kernel. No calculation results or state banks are cached.

The independent candidate freeze and all 16 handoff pins are preserved. Candidate checks passed 109 Rust tests, including all 351 complete raw/prepared outputs, 15 typed and binary64 witnesses, fresh configuration and ownership, and error priority. Formatting, Clippy, and explicit Rust 1.85 native/WASM compilation passed. Root independently reviewed the narrow runtime diff, reran normal Rust conformance (1,769 cases), rebuilt WASM, and passed six actual browser tests including the 351 frozen cases and input/token changes.

The existing five warmups, 25 measurements, 28 rules, 2,000 samples, complete outputs, and strict p95 budget remain unchanged. New timing and exact-head Linux CI acceptance are pending in this checkpoint. Historical failure evidence is retained without modification.
