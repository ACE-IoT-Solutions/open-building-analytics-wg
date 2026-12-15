# APAR worker transport optimization

The first PR40 CI run passed 146 browser checks and failed the unchanged 5 ms
warm APAR worker budget on the slower runner. Raw measurements and the original
failure are preserved here; neither the 28-rule/2,000-sample cohort nor its five
warmups, 25 measurements or threshold changed.

The worker now retains one immutable native input snapshot. Exact original UTC
text is checked before reuse, so a 100 ns timestamp change must pass the native
clock validator again even if its projected floating value would collide.
Column names, Float64 containers, signed-zero-aware values and equipment labels
must match copied snapshots. Every request still resolves current rule,
parameters and binding and runs the same native numerical kernels. Source 0.3
transport remains outside this cache.

The additive WASM `AparBatch` owns decoded values. Both construction and running
check native availability before inspecting input/configuration. The existing
`run_apar` API delegates through the same decoding/evaluation code, preserving
its behavior. Replacement frees the old handle only after construction succeeds.

Local checks passed all 351 independent APAR cases and five frozen output fields.
The unchanged 28-rule benchmark now has maximum p95 2.4 ms; both complete chart
cohorts passed at 2.4/2.5 ms with 3,998 segments. Six transport unit tests, current
native invalidation checks, 44 early unavailable class calls, the original 15
WASM container checks, Clippy, MSRV checking and 1,769 actual Rust cases passed.
The new browser check initially expected different error wording; its corrected
code/path assertion passed. Raw first and corrected runs are retained.

The generated review tables were also refreshed after CI detected stale derived
files. No card review state was promoted. Exact-head Linux CI remains a separate
acceptance gate; the original 247-pin admission remains historical and unchanged.
