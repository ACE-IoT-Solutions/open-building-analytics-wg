# Bounded history retention rationale

Root approved the Rust-only implementation described here. Python remains a separate workstream. This receipt makes no admission or performance acceptance claim.

## Observed loops

Python `packages/python/src/open_building_analytics/unitary_szvav/runtime.py`: `mean` scans every interval at line63; row/cut evaluation copies the complete bank at line264 before calling mean267; valid held intervals append at376 without retirement. On an uninterrupted N-row run this creates quadratic copying and scanning. Transitions append228 and scan271 without expiry; densely changing states also create quadratic work.

Rust `packages/rust/crates/oba-rules/src/unitary_szvav/bank.rs`: `hold` pushes intervals14; `mean` scans all retained intervals34, including expired intervals which it then skips. `fold.rs` calls mean175. Transition history appends118 and scans218–221. Thus Rust has the same asymptotic retained-history issue; this receipt makes no measured performance claim.

## Reviewed retention change

Keep per-signal intervals in chronological order with an efficient front-removal structure (Python deque; Rust VecDeque or a bounded cursor with occasional compaction). Immediately before evaluating a row, compute that signal's cutoff using the existing arithmetic `now - window`. Remove only intervals whose stored **end <= cutoff**. Keep any boundary-crossing interval completely unchanged, including its original start/end/value. All within-row cuts have nonnegative offsets; their evaluation instants and left boundaries cannot precede the row's boundary. The removed intervals therefore contribute zero overlap to every present/future cut.

Preserve all existing reset/proof/current-missing/structural/gap checks and precedence. Preserve chronological retained order, overlap computation, coverage/cursor tests, scale selection, accumulation order, overflow branch, signed zero and final division. Do not maintain an incremental sum, coalesce equal values, rebase endpoints, synthesize samples, or recompute oracle expectations. Python's temporary current partial interval at internal cuts is appended exactly as before; pruning affects only completed older intervals.

Similarly retire transitions with timestamp <= the existing `now - 3600` left-open boundary before row evaluation. Preserve the separate baseline/previous-state variables and every reset. Since later cuts have `at >= now`, these retired transitions cannot satisfy `at - 3600 < transition <= at`. Keep boundary equality exclusion exact. Warmup must still depend on the original baseline, never the oldest retained transition.

Scope the change to retention, with no change to card capabilities, classification, transport, summaries, confirmation, output trace completeness or expected files. Output storage remains proportional to N because full envelopes remain required.

## Verification obligations

Run frozen253 cases and source/guard controls unchanged, plus these36 independently reviewed large envelopes. Compare full Python/Rust envelopes, numeric binary64 and signed zero. Add retention-specific checks at exact expiry, a boundary-crossing interval, fractional offsets, zero/fractional/large windows, gaps/proof resets/missing current, maximum-scale arithmetic, internal test/mode cuts, dense transitions at the exact one-hour boundary, and independent warmup baseline. Compare against frozen pre-change implementations on bounded adversarial histories without replacing independent hand obligations. Preserve first incomplete attempt and every first mismatch. Any unsupported monotonicity or arithmetic precondition must retain the old path rather than assume equivalence.
