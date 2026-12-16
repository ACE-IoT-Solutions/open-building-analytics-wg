# Lazy error paths and result-only invalidation

Only diagnostic path allocation changes in native admission: four substitutions defer
formatting until the same original error branch. Every check, conversion, clock and
scientific operation stays fresh and ordered. Parameter edits invalidate snapshots/tokens
and exports without releasing parsed input; full Clear/manual replacement/error/close
retain their release behavior. Seven real-worker functional tests,209 Rust workspace tests,
2880 conformance cases,78 frontend units, types/lint and scoped1.85clippy pass.

Independent review passes323 old/current native controls and27 production-worker lifecycle
checks with the frozen source/asset hashes intact. New extractedWASM passes270+transport guards.

The first unchanged new-candidate quiet cohort passes both workers at p95 4.7ms and100k
capacity, but full200-row UI remains FAILED: median24.5ms,p9527.6ms against16.7ms.
No retry or budget change. Raw first samples, peer evidence and source preimages remain
lossless in the proof archive. Further layout work is a separate prototype.
