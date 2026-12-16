# Independent Rust retention cross-review

Verdict: CLEAR for the narrow completed-history retention change at
`064e145254cfa91b25f477ad0eef4cb8366fe358`, baseline
`7b25a56d8b9e32035899848747500ba099913122`.
Review followed completion of the independent Python implementation and validation.

Read the Rust implementation diff, complete retention tests, frozen bank, relevant old/new
fold control flow, source-custody receipt, author validation receipt/README, strict replay
and portable-verification drivers, and focused-test log. VecDeque retirement removes only
completed intervals whose end is at or before the existing row-left boundary. Crossing
intervals retain endpoints and order. Overlap/coverage, scale/accumulation/division and
within-row holding remain unchanged. Finite-cutoff guards preserve the existing Rust
nonfinite warmup path. Left-open-hour transition expiry preserves the separate original
baseline, previous-state tracking and all resets. No scientific witnesses, expectations,
card capabilities or classification semantics changed.

Reviewer execution was limited to Git diff/source inspection and hash/custody assertions:
all18 native/source hashes match the reviewed commit; the frozen bank is byte-identical
to baseline; the frozen fold has only the documented test Bank import/order adjustment.
Original/reference/candidate custody hashes match. Frozen compiled binary, replay driver,
strict comparator and36-result inventory hashes match the author receipt. All36 records
report success and no first mismatch. The comparator recursively checks full envelopes
and numeric binary64 bits including signed zero.

The author executed the Rust tests, conformance253, large36 replay, formatting and clippy.
This reviewer did not rerun native evaluation, tests, benchmarks, or decode/recompare all
large raw envelopes. Author execution is evidence, not reviewer execution. Bank-only
positive-offset comparisons do not append a temporary current partial interval; full-fold
internal-control tests and the independent full-envelope cases supply the complementary
cut evidence. Regression old/new agreement supplements independent hand expectations.
No blocker found; this review does not promote global capabilities or claim timed performance.
