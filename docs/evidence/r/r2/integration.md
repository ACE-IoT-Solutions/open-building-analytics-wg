# Native R package admission

The first R package batch contains R0, R1 and R2: all fifteen G36 multi-zone
conditions, sensor flatline, operating-state classification and independent
held-window utilities. The [frozen handoff](admission-manifest.json) binds all
58 package files and the thirteen new R card entries. The original three R
card revisions remain 8/8/6. The [independent review](peer-review.md) is clear;
its timestamp-parser finding was corrected before the final two-runtime runs.

Both pinned R versions pass 1,005 independent rule cases, 44 classifier cases,
25 stage fixtures, 156 final assertions, eight provenance rejection tests and two
positive CLI tests. Both clean package checks have zero errors, warnings and
notes. The [initial styler review](styler-review.md) found three CLI/test/guard
formatting differences. [Formatting completion](../postformat/verification.md)
applies them with identical parsed expressions, unchanged fourteen runtime
modules and all 23 R files formatter-clean. Both complete R runtime wrappers
were rerun successfully after that change. All 1,005 complete R outputs, including diagnostics and expanded
timelines, exactly match Python. [Native receipts](native-r2.md) record the
scope; earlier R1 draft receipts are retained as historical evidence.

The integrated branch passes `make lint cards test conformance`: 3,567 pytest
passes and one preserved legacy skip, 51 Rust tests and all 77 configured
mutants killed. Each of the five native reports passes 1,005 cases and matches
its current source digest. The resulting matrix has 64 verified cells across
sixteen rules; Axon and CDL retain explicit gaps. A fresh wheel built from the
source distribution passes all 1,005 cases with each of two CSV parsers from
an external directory, with complete output parity and byte-exact bundled
cards. The [installed-wheel receipt](installed-wheel.json) pins both artifacts.

A final [generic-stage alias correction](../stage-alias/verification.md) fixes
caller column names that collided with the internal timestamp field. The
root-authored hand fixture predates evaluation; the before-fix observation is
retained. Only the primitive stage API module changes; production folds and
kernels, cards, vectors and provenance guards are unchanged. Both complete R
wrappers pass again with 156 assertions (115 alias checks), and all 24 R files
match the formatter. [Independent review](../stage-alias/peer-review.json) is
clear. After rebuilding, two focused current source/clipboard and matrix
checks pass (CLI1.2m); no full browser rerun after this R-only fix is claimed
locally. The final remote CI gate remains required. The unused fixture basis
document moves byte-exact into docs; tests retain the original input and
expected JSON.

The CI matrix uses the actual pinned current and previous-minor container
wrappers. Only the current R artifact enters conformance; the previous-minor
report is separate evidence. A failed or cancelled R check explicitly fails
conformance. A legitimately skipped R job uses the tracked report, whose
freshness is still checked. Actual remote CI and R publication remain pending.

All 70 postformat browser checks pass in 52.0s before the later R-only
primitive alias fix, including all 1,005 actual worker cases
and Python diagnostics. The fixed 2,000-sample worker median/p95 is 0.20/0.20ms;
constant and alternating chart p95 values are 2.20ms and 2.10ms, within the
unchanged 5ms/16.7ms budgets. All source tabs remain native; missing languages
retain explicit reasons. Fresh Python diagnostics are prepared once in a
120s setup hook, outside individual timing cohorts, and the helper was split
to retain the authored-source size limit.

The full repository foreign-language run precedes the three AST-identical
formatting edits; all fourteen R runtime modules are unchanged. Both actual R
wrappers and the full browser suite pass again after formatting, and the five
reports match current source. Build, types and frontend lint/format also pass.

The [integration receipt](integration.json) records the final browser gate,
source/report hashes and the separate prior public acceptance scopes. New R
metadata does not change any original input or expected-output bytes. No
numerical AST or foreign evaluator implements R math. The API remains batch
only; no general IEEE-domain, year-history or allocation claim is made.

A real maintainer name/email remains owner-selected. Later R3 work includes
remaining families, the vignette and the authorized r-universe distribution.
The check-only reserved address is not a guessed contact or publication consent.
All other [owner-held decisions](../../owner-decisions.md) remain unchanged.
