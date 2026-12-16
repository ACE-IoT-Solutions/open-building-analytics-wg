# Saved-data attribution limits

The original attempt remains integrity FAIL (three strict RPC-prefix joins). All 135
scientific samples completed with proofs intact. A separate suffix-based join retains
all 135 rows, including four partial science rows and seven absent RPC entries. There
is no replay, source repair, reconstructed timestamp or complete cold CPU claim.

Complete-stage wall bounds, in milliseconds (median / p95):

| Rule | UI handler→reply (19 rows) | UI receive→structural DOM (19 rows) | Worker handler→reply |
|---|---:|---:|---:|
| fc02 | 10.803 / 11.624 | 5.210 / 6.615 | 10.583 / 10.925 (25) |
| fc06 | 13.511 / 13.933 | 5.178 / 6.497 | 13.418 / 13.627 (25) |
| fc04 | 5.908 / 6.334 | 4.644 / 6.285 | 5.728 / 5.944 (24) |

These are instrumented wall spans, not CPU time or acceptance statistics. The receive
marker follows the original observer listener; post→receive includes that work and
cannot isolate queue delay. DOM structure is not paint or the final original callback.
Selected task windows intersect RunTask/HandlePostMessage; nested intervals are unions,
not added. Named GC intersects some windows; style/layout/paint events exist elsewhere
in the trace but do not intersect the selected receive→structural DOM windows. This
neither proves rendering free nor identifies a dominant cause. Raw thread-duration
fields are retained without prorating them into CPU costs.

Full-profile leaf sample-count shares show unnamed WASM in separate workers (56.6%,
62.1%, 43.2%) alongside substantial marker samples (19.3%, 16.8%, 26.5%) and idle samples.
Profiles also include startup, proof/export and idle work; these percentages are not
per-request CPU time. UI workers are predominantly idle in these full profiles. Main
profiles include program/idle/marker/GC categories. No private function is assigned a
name or scientific stage: shipping WASM has no name section or proven index map.

The three recipes differ in request size, input columns, predicates and output shape.
The amended v2 analysis names actual presentation fields processedMeans.M/O/R (fc02,
fc06) and none (fc04), rather than inferring their count by subtraction. This does not
make means the cause of cross-recipe differences. First analyze.py and summary remain
unchanged beside v2, as do both failed offline-authoring attempts. Root's independent
review is explicitly bound to the first summary/analyzer, before that amendment.

No comparison of these instrumented latencies to uninstrumented acceptance is valid.
Current evidence supports a bounded native-stage witness proposal, not another kernel
optimization or performance acceptance attempt.
