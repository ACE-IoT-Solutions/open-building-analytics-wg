# VPACC hosted performance correction

The first hosted web job for source `320cb14e4fbda2eec3ae62466f783f13b2216f01`
(run `49656050243`, job `152941917441`) passed 220 of 222 tests. Its unchanged
worker budget failed at zone temperature; the complete artifact also records a
reheat failure. Worker p95 values were airflow 4.9 ms, zone temperature 5.1 ms,
and reheat differential 5.2 ms against a strict 5 ms limit. The complete chart UI
p95 was 16.8 ms against 16.7 ms. The two original measurements are retained here.

Artifact `16933549787` was downloaded with the GitHub plugin. Its 10,367,648 bytes
match SHA256 `d607485e3515b28f60ecf49b59ef1ed7eee514a5bb02696bd6ff8072e1b6dde8`.
The complete ZIP is also retained under `_generated/`. All 62 extracted files,
including passing controls, remain in the external proof
at `/tmp/oba-vpacc-hosted-performance-proof-20261215/first-hosted-web-failure`.
The custody manifest pins every file. The raw job bytes were retrieved through
`gh api --allow-escape-sequences` because the plugin provides decoded text only;
their compressed copy is retained here.

The approved correction retains only immutable decoded JSON syntax in a
`VpaccBatch`. Every parameter request decodes its current lexical parameters and
runs the existing availability, admission, exact clock, calibration, row and
kernel phases. No admitted history, clock, configuration, numeric baseline,
CUSUM state or result is cached. Source replacement, clear and failures release
the owned capture; invalidation retains source as before. Original request text
continues to be exported. The original stateless entry point remains available.
No rule mathematics, result construction or shared JSON policy changed.

Before production edits, local diagnostics attributed 0.8–1.1 ms median to
WASM syntax decoding, compared with 2.2–2.5 ms median for complete native
VPACC calls. These are diagnostic direct calls, separate from worker and UI
acceptance. The existing economizer syntax-only constructor exercises the exact
same safe parser on the exact VPACC request bytes. CPU profiles, samples and
native host phase measurements are retained with hashes; host timings do not
establish WASM proportions.

Before/after frozen controls match byte for byte. They cover original stateless
results, private-number sentinel objects, bad parameters, atomic snapshot
invalidation, recovery, two independent handles, clear and invalidate. Additional
controls froze the original worker's accepted singleton/nested-array and null
parameter coercions before preserving those behaviors. Direct batch controls
also verify availability before accessing poison JavaScript inputs and independent
handle ownership. The committed browser regression compares retained execution
with fresh original stateless requests across all three channels.

The first production functional run used stale assets from before the coercion
correction and failed the new regression; its log is retained. After the corrected
production build completed, all 9 functional tests passed, including the 85
independent rich histories and the 48 lifecycle/parity checks. Rust conformance
passed 2810/2810 cases; the installed CLI passed 73/73 VPACC card vectors. Rust
unit/integration tests, strict WASM clippy, formatting, web types, lint and all 75
web unit tests passed. Current source produces Rust digest
`462f0a3851c90c36c550bf05353ee0e44479503e6df9ec261b99453395e7b839`;
final integration must bind reports to its own composed source.

Independent source/functional peer review is CLEAR within its stated scope. Its
192 lifecycle/coercion/error events, six valid source replacement exports and
72 direct API checks passed against frozen original-worker/native authority.
The first three peer direct checks failed because its malformed-parameter oracle
assembled valid outer JSON; the peer froze the corrected standalone oracle
before rerun and preserved both results. The complete peer archive and hashes
are retained here. Peer checks are regression parity, not independent arithmetic
or performance acceptance.

The first quiet production acceptance passed both unchanged tests with one
worker and zero retries under scoped caffeinate. Original 2000-row worker p95
values were airflow 1.6000001430511475 ms, zone temperature
1.5999999046325684 ms and reheat differential 1.7000000476837158 ms against
5 ms; each kept five warmups and 25 measured samples. Complete 200-row signed
chart UI p95 was 6.400000095367432 ms against 16.7 ms, preserving all
20 samples and zero warmups. Source, WASM and unchanged performance-test hashes
and every first raw sample are retained. Hosted CI acceptance remains pending.
The actual new WASM crate was also extracted and built with the exact pinned
core package and no checkout fallback. Both original and owned entry points
passed all85 independent rich histories, direct owned guards passed, and the
production-worker mirror using that extracted binary passed9/9 functional tests.
See standalone/review.md for exact package/build affinity and preserved failures.

These rules remain educational reference screening logic, not commissioned controls.
