# Prepared canonical streaming: bounded edge proof

`PreparedRuleState` adds borrowed, preallocated stepping for all 16 existing native
canonical rules. Callers choose a finite physical-row budget. All output/history is retained;
there is no density assumption, eviction or unbounded-history claim. Existing archive APIs,
predicates, summation order, windows, control cuts and scientific fixtures remain unchanged.
Owned `finish` snapshots allocate outside the measured step.

The frozen contract and controls preceded native execution. `inputs-v2.json` pins all
1,005 original canonical cases and 3,031 original card/input/expected files. The first
source-only index missed flatline because of a folder assumption; both indexes are retained.

Rust 1.85 results:

- Safe dev-only allocation-counter 0.8.1 compiled and executed. Positive sentinels detect
  allocations and freeing preexisting objects. Every measured step checks both allocation
  and deallocation counts/bytes, including finite/order/capacity refusals.
- Five focused controls passed: all 16 rules with dense history, explicit capacity, atomic
  refusals, all three interior control cuts, snapshot independence and legacy error adapters.
- All 1,005 original canonical inputs passed every two-chunk split with zero measured heap
  operations during borrowed stepping and complete agreement with the existing batch output.
  This is regression evidence; the unchanged independent expectations are checked separately.
- The standard current CLI conformance producer passed 3,405/3,405 cases using the existing
  expected files and acceptance policy, including its existing batch/stream comparisons.
- Composite workspace coverage passed 404 unique native tests, with strict workspace Clippy
  and formatting. Native-host WASM crate tests are included; this is not a WASM build claim.
  Workspace doc targets contained zero tests.

The first compile stopped at a test-only moved `Option` (E0382), before any test executed.
Replacing outside-counter `unwrap()` with `take().unwrap()` fixed test ownership. The first
unfiltered workspace run then passed 267 library tests and earlier integrations, but found a
stale APAR catalog assertion that still treated SQL as unavailable. The reviewed test-only
correction admits SQL with its exact existing path; corrected catalog and all remaining
targets passed. The initial failed command is retained. There was no all-green single
workspace invocation, and unchanged allocation/canonical tests were not repeated to hide it.

Implementation commits are 18e76f49, test ownership f7de88b0, catalog-only b6831273 and
format-only 01fbadaa. Base is c1909d619f7ad9dc7e26429a1cb0638450202a81. The profiler is
absent from the normal dependency graph; Cargo.lock adds only that dev package/reference.
No authored unsafe code or production profiling dependency was added.

The external proof retains all first logs, source snapshots, exact used binaries, ordinary
report, dependency/runtime custody and complete manifest. `_generated/archive.json` pins it;
the compressed full manifest is committed without the binary archive. `seal.py` performs
saved-file custody checks only. No source oracle, browser/timing campaign, installed/extracted
SDK recut or global availability promotion is claimed by this task.

Saved-only count correction: the original 1011f01d receipt and sealed archive said 414.
The remaining integration logs total 82, rather than the hand-counted 92. The exact
composite is `(317 - 4) + 5 + 82 + 1 + 3 = 404`; four initially passing catalog tests
are counted once through the corrected five-test target. No target was omitted or replayed.
The original archive/receipt remain unchanged. `_generated/count-correction.json` pins
the saved logs and corrected calculation; Root's independent single workspace invocation
also observed 404 passes.
