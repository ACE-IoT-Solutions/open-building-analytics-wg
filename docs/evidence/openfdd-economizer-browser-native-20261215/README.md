# Economizer browser workspace evidence

This source change adds a dedicated native worker and qualified CSV workspace to
`openfdd.econ-1` through `openfdd.econ-6`. It changes no capability, scientific
card, vector, native predicate or native temporal arithmetic. The corrected
metadata parent is `0e555b9cf8cd27ef103dafa3bbc421502baa303d` (locally cherry-picked
as `2534ab3a`). The later presentation-only metadata parent is
`b76c6ef5fdfb117c91bf4d8fe885eb2d4b617251` (local `c75b43ba`); it supplies
actual six-rule governing expressions, 43 typed symbols and supported notes math.
Its trusted registry SHA256 is
`aa880c43bdd59515f17a74f26b1c701932d058fd52cc9eb38392e51088d738ae`.

The dedicated worker calls native availability/configuration preflight before CSV
parsing. Standalone JSON fragments are syntactically framed and their parsed
copies discarded before the original numeric text is concatenated. Calendar
clock strings and equipment identity labels are retained exactly. CSV numeric
conversion accepts only full-match finite ASCII numbers. Weather is a separate,
passive caller-owned sidecar; native code alone performs source weather reduction,
association, gates, confirmation and summaries. ECON-5 requires the explicit
same-preheat-coil declaration. Evidence locators are never fetched.

Native output retains exactly `profileId`, `raw`, `confirmed`, `summary` and
`sourceSummary`. The worker owns complete arrays and original result JSON. The
bounded UI reads one native observation at a time; explicit download emits the
original native result JSON. Input edits invalidate snapshots and exports. The
prior 104 pages and existing workers retain their teaching branches.

These are educational reference screening rules, not commissioned controls or
certificates of healthy equipment. Source capabilities remain `not_implemented`.
Actual positive native proof uses the temporary `final-positive-web` artifact
from Rust source `be0eaf16ae942391d20284852b53222e6bacb747`; it is not a capability admission or a JavaScript evaluator.

## Validation and remaining scope

After that presentation overlay, actual browser checks passed for all six visible
governing equations, populated symbol tables, nonempty rendered note mathematics,
mobile layout, keyboard focus and axe. Final web unit tests passed 68/68; schema
types generation/check, Vue typecheck, lint, boundary and production build passed.
The production build retains the existing large-chunk warning. These content and
source checks are separate from the earlier exact native replay and quiet timing.

The browser suite uses the frozen 355-case native corpus: 350 strict complete
five-field successes and five typed SQLSTATE22003 refusals. Four older refusal
fixtures additionally carry profileId metadata; comparison projects only their
error code/state, leaving fixture bytes unchanged. Original 354 expectations are
never rewritten.

The suite also covers native configuration priority over malformed CSV, fragment
injection refusal, input/parameter/role/identity/weather invalidation, exact native
download, zero outbound requests after ingress, mobile layout, keyboard focus,
axe, a 100,000-row CSV and all 104 prior page routes. Capacity budgets remain
60,000 ms complete evaluation and 250 ms interface response. Generated logs and
receipts under `_generated` are machine output and are excluded from authored
source length limits; logs retain original CLI whitespace, including failed-run
receipts. Authored source passes the whitespace diff check. Frozen source evidence
PNGs are not edited.

The final explicitly coordinated quiet capacity run used that exact aa880 artifact:
100,000 rows, 3,800,153 CSV bytes and 397 ms from ingress through native result
display. Interface response passed the unchanged 250 ms assertion, exact native
arrays downloaded, and there were zero outbound requests. This measured native
artifact predates the later presentation-only mathematical content overlay; that
content is checked separately and does not change the timed native evaluation.

Initial harness failures are preserved separately: a wrong working-directory
copy left the all-unavailable artifact active; the first true positive replay
then exposed an error-fixture metadata mismatch in the comparator. The corrected
comparator passed every case. A broad test-name filter also ran an initial 100k
capacity test before the final coordinated window; that measurement is historical
and is not the final performance receipt.

No trend is plotted: broad UTC clocks and microticks retain exact native results
without a JavaScript plotting-domain conversion. The W3 trend interaction remains
pending. Quiz and public/native capability admission are deferred.
