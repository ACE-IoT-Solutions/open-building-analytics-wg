# Native allocation reduction diagnostic

Measured on 2026-12-13 with Node v26.13.1. The same 2,000-row FC1 fixture, 10 warmups and 50 timed calls improved from median 1.464167 ms / p95 1.776666 ms to median 0.161000 ms / p95 0.277167 ms. Both runs produced identical elapsed-time summaries. These synchronous Node calls exclude browser worker transport and scheduling. Their diagnostic cohort differs from the unchanged browser acceptance cohort of 5 warmups and 25 timed calls with strict p95 below 5 ms. Only that browser gate establishes acceptance.

The original diagnostic script saved aggregates, not individual samples. Raw samples are unavailable for both Node measurements; the JSON records this limitation explicitly. No values were reconstructed or fabricated, and no extra cohort was run to replace them. Browser acceptance retains its actual timed samples separately.

Batch input columns now bind once to borrowed slices and feed a normalized, fixed scalar row into the same private fold used by public streaming samples. Settings and role bindings compile once; diagnostic vectors collect directly; batch finalization consumes buffers while public streaming finalization retains independent snapshots. The WASM binding uses a checked typed-array cast instead of constructing a duplicate JavaScript buffer. No public API or predicate changed, and no unsafe code was introduced.

The optimized WASM is 195,832 bytes, or 84,420 bytes with deterministic gzip. Native and compiled-WASM checks each passed all 71 vectors; native batch/streaming comparison includes complete diagnostics and timer timelines. All 16 Rust tests, clippy with warnings denied, generated TypeScript checks, and the locked Rust 1.85.0 check pass.

The fixed seven scalar slots and scalar history serve only the current three-rule slice. Output arrays still grow with observations, streaming snapshots clone their output buffers, and input/output conversion allocates. This is not a claim that the whole streaming API is allocation-free. See [the machine-readable receipt](native-worker-allocations.json) for the fixture, observed measurements and binary hash.
