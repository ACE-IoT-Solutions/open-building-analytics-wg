# APAR output buffer transport

APAR serialization now copies floating series into one owned JavaScript buffer
and flag series into another. Each output array is a disjoint view. For the
unchanged 28-rule, 30-run, 2,000-row cohort, this reduces backing buffers and
transferred handles from 15,180 to 1,680. All 195,840,000 output bytes remain.
The generic encoder and native kernels are untouched.

Array constructors, values, lengths and keys remain the same. Buffer identity
changes: APAR series share two buffers per run. Element ranges never overlap,
and every run owns fresh storage. The worker deduplicates APAR transfer identities.
Other rule families retain their original encoding and transfer path. Ownership
proof covers empty, singleton and 2,000-row outputs, independent element mutation,
detachment, subsequent runs and lifetime after freeing the native batch.

All 351 frozen cases have byte-identical actual WASM outputs against the prior
artifact, including diagnostics, timeline and flags; summaries match exactly.
Native conformance passes 2,737/2,737. Its fresh source-bound report digest matches
the candidate; the checked-in report and matrix require refresh after integration. Browser controls, web tests, Rust tests and
quality checks are recorded in receipt.json. No vector, oracle, parameter,
binding, predicate, sampling or budget source changed.

First paired local production-worker profiles retain complete samples and V8
traces. Both retain a slow r08 sample. The baseline's local r08 tail overlaps
renderer major GC while its worker handler takes 0.440ms; the candidate's tail
also overlaps renderer major GC with a 0.531ms handler. These explain local
observations only. GC persists; no claim is made that remote GC caused the CI
failure or that this patch guarantees hosted acceptance. No timed cohort was
repeated. Hosted CI must evaluate the new source with original tests and budgets.

The profiling harness appended only CDP tracing hooks to an external copy of the
unaltered worker latency test. Profiling ran one baseline process, then one
candidate process, each under scoped caffeinate -i. The original repository test
is unchanged. Generated traces and logs are execution evidence; gzip preserves
their exact contents. WASM binaries remain outside git with pinned hashes.

Rules are educational reference screening logic, not commissioned controls.
