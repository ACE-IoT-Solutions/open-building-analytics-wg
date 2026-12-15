# APAR allocation margin on the current Source catalog

This admission starts at main `50632744`, with 87 cards and 65 native Rust rules.
It adopts the independently reviewed `ea9d1d46` optimization without changing any
of its six maintained source/test paths. Root's independent review is preserved
here. The original implementation freezes, deployment failure, allocation profile,
complete 351-output before/after comparison and first quiet timing cohort remain
in `../apar-allocation-margin/` as historical evidence on the earlier 81-card base.
Its old report/asset hashes are not asserted to describe the current catalog.

The optimization removes repeated card cloning and immutable operand-label lookup,
reserves diagnostic capacity and preserves exact display-coordinate identity.
Every native clock, input, equipment, parameter and binding check still runs.
Every row and predicate still evaluates; there is no result or state cache.
No card, capability, schema, Source kernel or expected fixture changes.

The actual current Rust producer passes all 1,928 cases. Its report and the matrix
are refreshed, followed by the content build; old 1,769-case reports and 81-card
assets were not adopted. All six foreign reports are byte-identical to current
main. The current matrix has 239 verified cells, with unavailable and not
expressible cells retained honestly.

Actual current checks pass: 115 Rust workspace tests, Clippy, formatting, explicit
Rust 1.85 all-target checking, package metadata sync, 53 Node tests, TypeScript,
lint, formatting and production build. The newly rebuilt WASM passes all 183
Source screening cases, 65 boundary controls and 44 unavailable-target checks
with no caller-object touches. The affected production-browser subset passes
46 tests, covering actual APAR 351-case outputs, cache/session boundaries,
Source capture and exact clocks, screening pages and local CSV, old chart bands,
read-only C5/C7 metadata and mobile accessibility. Its adapter excludes the
original worker latency test; this subset makes no performance acceptance claim.

The original unchanged nine-test quiet cohort passed on its first run: worker
maximum p95 1.30 ms and both complete chart p95 values 2.00 ms, against unchanged
5 ms and 16.7 ms limits. Its 28 rules, 2,000 rows, five warmups, 25 measurements,
30 full native evaluations, six paths and 3,998 segments remain unchanged. Full
current-base CI remains required, including all 162 production-browser tests and
original performance cohorts. No published-site or deployment success is claimed.

The isolated functional adapter changes only test selection and preview port.
The first attempted adapter write used a redundant `web/` prefix from the web
working directory, so no file was created and no test ran; the corrected adapter
then completed all 46 tests without retrying a test failure.
