# Retained economizer JSON transport

The first hosted F7 web run failed the unchanged ECON-3 worker budget (median
3.6ms, p95 5.9ms). Its complete artifact, job log and raw samples are preserved.
A separate baseline CPU trace found raw JSON decoding, serde deserialization and
allocation hot in the actual worker. Debug-name reconstruction maps the sampled
functions to the production binary using identical code/function/type/export/data
sections. The attribution trace was captured while other CPU work could be active;
its sample weights are not strict elapsed CPU measurements.

`EconomizerBatch` retains only the original parsed JSON history, binding and weather.
Every call parses current lexical parameters and executes the existing complete
native `evaluate_request`: availability, identity, configuration, roles, clock,
weather association and the full fresh fold remain in the same native path.
No admission decision, context, state, output or parameter resolution is cached.
The worker also reuses its immutable display frame. Independently framed immutable
fragments are reused; every new parameter fragment is freshly framed and validated.
Source replacement and clear free the native handle. Snapshot invalidation keeps
qualified source input available for a later fresh evaluation, as before.

Actual WASM checks match all 355 complete raw JSON outputs and failure envelopes
against the previous artifact for both ordinary and retained APIs. Further guards
compare 42 fresh parameter evaluations and 54 typed-priority cases. Existing browser
controls cover frozen outputs, parameter outcome changes, 100k CSV, exports, source
replacement, roles, identity, weather and stale tokens. No scientific, oracle,
vector, parameter, sampling or budget source changed.

One quiet paired capture ran the original three production budget tests once per
artifact, with scoped caffeinate -i and all first samples retained. ECON-3 worker
p95 changed from 1.8ms to 0.7ms; the six-rule maximum changed from 1.9ms to 0.9ms.
Both complete UI cohorts passed. These local results require new-source hosted
acceptance; they do not erase the first hosted failure or claim it passed.

The receipt pins actual WASM hashes, quality results, source-bound Rust conformance
and extracted-package evidence. Native core sources are unchanged, but the normal
Rust corpus digest includes WASM source: its checked-in report and matrix require
refresh after integration. Generated logs, traces and samples are compressed,
byte-preserving execution evidence. WASM binaries remain outside git.

Rules are educational reference screening logic, not commissioned controls.
