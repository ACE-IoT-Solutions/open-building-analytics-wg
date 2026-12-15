# Combined APAR native admission

This checkpoint integrates 28 independently handwritten APAR conditions in Python
and Rust, including the public Python dispatcher, Rust CLI, WASM worker, examples
and explicitly bound CSV playground. The combined catalog contains 81 definitions;
59 have native Python/Rust implementations. The matrix contains 227 verified cells.
Other APAR languages and the VPACC/unitary numerical policies remain unavailable.

The immutable [manifest](manifest.json) pins 247 current source, report and evidence
files. The [independent composition review](independent-composition-peer.json)
verified these pins, the 7,614-file preservation ledger, all seven fresh report
digests and focused Python/WASM/worker availability guards. Its one missing
historical-review pointer was closed by copying the exact original review.

The frozen [acceptance receipt](acceptance.json) records the actual sequence and
limits. Its Rust test count was manually added incorrectly: the separate
[count correction](rust-test-count-correction.json) sums the unchanged raw logs to
**105 workspace tests**, including the minimum Rust 1.85 run. The historical
manifest and receipt were preserved rather than rewritten.

Validation includes:

- Actual normal runners: Python/Rust 1,769 each; PostgreSQL/R/Axon 1,418 each;
  DuckDB/CDL 1,005 each. All seven reports are fresh and passing.
- A wheel rebuilt from sdist and installed outside the checkout: all 81 bundled
  cards, two loaders over all 1,769 executable cases, bit-exact complete outputs,
  notices and 66 unavailable-rule keyword checks. Final wheel SHA-256:
  `199b168b6fc66e72a7a52466a08717e35092c1fef790a8e6956f4af23d00997e`.
- Both supported R versions: 506 assertions, clean package checks, 1,418 cases
  and byte-identical full observed captures.
- The first full browser run passed 146 of 147 tests. Its canonical-only fixture
  helper accidentally admitted new APAR rules and coerced equipment identities.
  APAR's own 351-case worker test and all performance cohorts passed. After
  restoring the canonical helper's exact 0.2/1,005-case scope, all seven tests in
  that file passed; the mounted-path check also passed.
- All 28 APAR workers met the unchanged warm 2,000-sample 5 ms p95 budget
  (maximum 3.8 ms). Both complete APAR chart cohorts met 16.7 ms, with six paths
  and 3,998 segments. Existing chart and three 100,000-row capacity cohorts passed.
- A prior full Python suite had 6,960 passes, one legacy skip and one obsolete
  metadata assertion; all 310 affected metadata checks passed after correction.
  The later availability-only dispatcher change passed 810 affected checks,
  normal conformance and the freshly installed wheel. No fresh all-green full
  Python-suite run is claimed for that later boundary overlay.

Raw first failures, corrected runs, source snapshots and R captures are retained
under `_generated`. Numerical modules and all golden inputs/expected values are
unchanged by the final availability corrections. The canonical and Source rule
files remain exact; APAR cards change only the two native implementation entries.
C5/C7 rule files remain byte-exact against their admitted source checkpoints.

This receipt does not claim a public native APAR deployment, registry publication,
a standalone published Rust artifact or implementation of the other four targets.
Those are separate workplan gates.
