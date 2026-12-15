# APAR allocation margin

This isolated change starts at main `a80d134f`. The deployment failure remains in
`_generated/deploy-a80-first-failure.log`: rule 21 worker p95 was 5.5 ms and the
alternating chart p95 was 21.2 ms. The unchanged limits are 5 ms and 16.7 ms.
Successful earlier PR runs do not erase that failure or prove deployment acceptance.

## Actual work removed

Each evaluation still resolves the selected rule, current parameters and binding,
then validates the complete original clock, column shapes and equipment identity.
It constructs fresh bank, occupancy, mode, transition and confirmation state.
Prepared input reuse and the worker token protocol are unchanged.

The resolver now borrows the same immutable compiled card that `describe` previously
cloned. It still reads every parameter definition and applies every existing guard.
The native fold compiles its immutable stage/role/parameter labels once for that
fresh evaluation, instead of repeatedly inspecting JSON definitions in every row.
It preserves ordered unique operand names and the existing primitive calculations.
All row values, bank updates and predicate calls still occur. Diagnostic vectors
reserve the known row count instead of growing and copying repeatedly.

No predicate, normalization, smoothing formula, clock rule, summary or public API
changes. There is no native result cache, retained contract or retained fold state.
The parameter values in the temporary plan cannot outlive their fresh evaluation.

Exact-clock charts previously received a fresh timestamp buffer with every native
result, causing the unchanged signal path to be recomputed. A component-local
helper now returns the previous display coordinate array only when all values are
exactly equal with `Object.is`. Changed values, signed zero, lengths and caller
buffer mutation are covered. This is display geometry reuse; native clock admission
and evaluation remain mandatory on every request. No data is persisted or uploaded.
All native intervals and all 3,998 band segments remain displayed.

## Before and after evidence

A separate counting-allocator driver profiles the same 28 fixtures with 2,000 rows,
five warmups and 25 measured full evaluations. The driver is outside production;
its System allocator instrumentation is not part of the library. For rule 21,
allocations fall from 780 to 146 and allocated bytes from 1,035,659 to 517,141.
Its instrumented native median falls from 1,037.7 to 799.2 microseconds. These
nonexclusive profiling times are explanatory evidence, not acceptance timings.

Separate baseline and changed public core consumers produce byte-identical complete
outputs for all 351 frozen APAR cases, including diagnostics, timelines and errors.
No expected result was generated or edited. The ordinary Rust producer passes all
1,769 cases and the 81-definition matrix is rebuilt from its actual fresh report.
All 109 Rust tests, Clippy, formatting and explicit Rust 1.85 checks pass. All 51 Node
tests, frontend types, lint, formatting and production build pass. Three new display
checks verify identity, exact invalidation and Vue computation behavior.

In a coordinated quiet window, the first unchanged nine-test APAR production cohort
passes in 4.1 seconds. Actual worker evaluation passes all 351 independent cases.
Across all 28 rules, the original 2,000-row, five-warmup, 25-measurement cohort has
maximum p95 1.30 ms. Each rule still executes 30 full native batches, with one input
registration and 29 retained-input calls. Constant chart median/p95 is 1.70/2.00 ms;
alternating is 1.60/2.00 ms. Both retain six paths and 3,998 exact segments.
Raw samples are preserved outside Playwright cleanup before being copied here.
Only the isolated preview port/config differs; no test body, fixture, warmup,
sample count, threshold or domain requirement changes.

The initial source freeze is preserved separately. A Clippy-only `then_some`
spelling cleanup follows it; neither version changes a primitive operation.
The first type check ran before the local WASM package existed and correctly
reported missing declarations; the final check after the real build is clean.
A first formatting command used the wrong working directory; its failure is retained.

Linux CI, full-suite and published-site acceptance remain separate pending gates.
No deployment or registry publication occurred. Root owns independent source review
and subsequent integration; this branch does not alter the frozen C6 worktrees.
