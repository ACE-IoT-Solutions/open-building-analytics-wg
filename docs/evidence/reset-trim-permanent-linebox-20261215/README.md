# RESET/TRIM permanent line-box candidate

Only conditional `:empty::before` placeholder selectors change: counts, cells and code now always carry a zero-width NBSP pseudo-element. This preserves line boxes while invalidated numeric values are genuinely blank. Scientific source, worker behavior, full displayed text and matching-font width measurement remain unchanged.

Types and lint passed;78 frontend units,7 actual-worker browser tests passed. Desktop/mobile/200% text geometry checks passed with identical pending geometry and blank/inert cells. Wide Unicode, combining, emoji, ligature and long-decimal presentation checks passed across all3 viewports, every200x9 native field and2000-row exports. Source/package/dist hashes and actual static dist are frozen externally at `/tmp/oba-reset-trim-permanent-linebox-proof-20261215`. Preview4278 serves this dist. No timing acceptance has run for this candidate.

The preceding fixed-column candidate remains a failure: original worker p954.6/4.5ms passes, UI p9531.2ms fails,100k passes. Its first raw samples and original thresholds are preserved. Diagnostic attribution identifies substantial per-cell related-style-rule invalidation during blank/refill and smaller repeated textarea/syntax/measurement work. Detailed tracing adds large overhead; absolute diagnostic timings cannot replace acceptance. Source/evidence review is required before separately authorized timing. Raw original trace stays preserved externally.

The generated proof archive contains prior first acceptance results, diagnostic summaries/hashes and all new functional results plus freeze. No request-source/override behavior changes were made.

## First original performance acceptance: FAIL

After independent peer CLEAR, Root granted one quiet original cohort and paused its running Python process; other agents were quiet. User/system workloads remained active and untouched. The actual frozen9b5ce59d dist and originalspec were used without rebuild. All10,902 source/dist/package hashes remained identical after the run.

Worker RESET median4.4ms /p954.6ms and TRIM median4.3ms /p954.5ms pass the unchanged<5ms threshold. UI median26.6ms /p9531.1ms fails the unchanged<16.7ms threshold. All20 rawUI samples and25worker samples perrule are retained.100k capacity passes with exact last-row reachability, complete export and zero outbound data requests.2passed/1failed. The firstfailure is preserved; no retry occurred.

This candidate does not solve UI latency and is not accepted as a performance fix. Root was notified and the CPU lease released immediately after the result. `_generated/acceptance-first.tar.gz` preserves logs, raw samples, originalspec/config, affinity and hash receipts.
