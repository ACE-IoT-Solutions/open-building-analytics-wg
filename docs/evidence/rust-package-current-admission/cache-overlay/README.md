# Native cache base follow-up

The final Native PR40 base adds an immutable APAR input transport snapshot. Its six
maintained sources were hash-checked against the frozen upstream overlay and independently
reviewed. The core Rust crate, numerical kernels and CLI source remain unchanged; prior
standalone package/1,769-case proofs retain their scoped validity.

The F7 worktree rebuilt its own WASM and production artifact, refreshed the actual Rust
producer and matrix, and passed nine affected functional browsers. These exercise all 351
APAR frozen worker cases, changed parameters/bindings/inputs, the 100 ns clock refusal and
38 unavailable unitary calls. Actual compiled-WASM scripts separately passed 44 early
unavailable constructor/run calls with zero proxy reads, three malformed timestamp
containers and the original 15 timestamp-API admission controls. All 39 Node tests and
MSRV 1.85 WASM checks passed.

The earlier full 147 browser tests, mounted test and raw performance cohorts are preserved
as the pre-cache snapshot. This follow-up does not claim another whole-suite or timing run.
Upstream cache performance and its original Linux failure remain separately attributed in
Native PR40. All seven reports are fresh for this final F7 runtime source; publication and
merge approval remain pending.
