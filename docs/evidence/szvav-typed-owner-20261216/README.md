# SZVAV typed immutable output

This representation-only candidate replaces complete native JSON Value storage with private
Rust output structs. The operational fold appends already-computed primitives at the same
locations; calculations, iteration, retention, classification, reason priority and authority
inputs remain unchanged. The public raw API retains its Value adapter. The owned API retains
complete typed output and borrows bounded row/segment serializers; full export remains lazy.

Base: `04bee557d2bd5c489da63bb96a8d6c3be10c48a5`. Output declaration order preserves historical
lexical JSON object order. Transition counts stay f64, state/source-row members stay integers,
nulls and signed zero stay explicit, and empty segmentFields stays empty. State classification
is unchanged; only its already-derived object is adapted for storage. No worker, UI, schema,
card, source authority or expected result changes are included.

Fresh Rust1.85 WASM SHA256:
`b159199d29ddffc9ce938be77dc9c61413389ce26fa63dd7088f9bae7d866443`.
Frozen old WASM: f8addf350c6b68aaad719297b7e96cc5a0c1db6c9738757b2dd8ab99a46ef3ce.
All253 hand envelopes and24 transport controls match original raw bytes. Old/new comparison
also matches258 owned snapshot strings and1533 page strings exactly; invalid direct reads
leave the owner unchanged. All36 large hand envelopes match complete original0381 raw bytes,
with every row/segment window checked. Actual HTTP browser tests pass43 cases: native/lifecycle3,
diagnostic1, RPC2, large36, capacity100k1. Physical14 NIM and14 bad-card variants preserve refusal
and prepayload behavior. Root's failed FIRST-f8 campaign remains unchanged; no timing or
performance acceptance is claimed.

Rust1.85 workspace291 tests, strict Clippy and formatting pass. Fresh global3405 and native
profile253 reports pass without namespace promotion. Web typecheck, boundary check,12 unitary
Node tests and fresh Vite shipping build pass. An explicit presentation-only fixture checks
float/integer kinds, -0.0, nulls, Unicode and byte ordering against the frozen Value serializer.
Existing frozen-fold comparisons remain in place.

The global length checker fails on the inherited baseline archive-manifest.json (135562 lines;
SHA58e2a1993cfa728fc09d38f2f6ddd1042f31fba886da01872a2fc7284cffe08b), byte-identical to04bee
and lacking a baseline allowlist entry. No exemption was added. All changed authored Rust
modules are under500 lines (fold490). First formatting failure and inherited length failure
are preserved; final formatting passes. An external receipt-validation attempt used system
Python without jsonschema, then succeeded in the existing integration environment. No candidate
mismatch was discarded.

Proof bodies, old/new artifacts, independent large bodies, exact commands/logs, raw outputs
and per-file source custody are recorded in receipt.json. The bounded portable archive is
now complete after Root restored disk headroom; portable-receipt.json pins the reread member
ledger and archive hashes. Build targets and live logs are excluded. Independent review precedes
any timing, integration or promotion.
