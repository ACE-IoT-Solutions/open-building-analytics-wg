# M1 live deployment and remaining acceptance work

The first slice was deployed from commit `7619ed1a4982c819dbd7775760f93c4e19cd0a48`.
PR3's seven CI jobs passed at `93bf5c8`; the squash commit has the same source tree.

- [PR3 CI](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49134589031)
- [First deployment](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49135177064)
- [Live portal](https://ace-iot-solutions.github.io/open-building-analytics-wg/)
- [Machine-readable receipt](m1-live-acceptance-7619ed1.json)

Actual public-URL checks, using Chromium rather than a local preview:

1. All three rule deep links cold-load successfully and evaluate in their WASM worker without
   page errors or error alerts.
2. The actual deployed worker reproduces all 71 independently authored vectors, with exact raw,
   confirmed and summary outputs.
3. Selecting the FC1 pressure-boundary case and reducing pressureError to zero changes the visible
   result from pass to fault.
4. The public matrix identifies the deployed commit and has nine verified Python/Rust/SQL cells.
5. The three worked-example CSV downloads preserve exact repository bytes, including line endings.
6. The distributed original-code license notice is accessible over HTTPS.

Cold request timings in the JSON include network download and initialization. They are distinct
from the warm 2,000-sample worker benchmark. Linux PR CI measured 3.20 ms median and 3.80 ms p95
for that worker benchmark, below its unchanged 5 ms limit.

The tiny SQL fixture portability step took about 12 seconds after collecting temporary-table
statistics, compared with 7m47s in the first CI run. The SQL itself and normal optimizer/JIT
settings were unchanged. See [the planner profile](postgres-planner-profile.md).

## M1 is not yet accepted by this receipt alone

W3's complete slider-to-chart frame budget needs separate evidence. The first actual 2,000-sample
UI measurement was 23.70 ms median / 28.70 ms p95, above the 16.7 ms target despite fast worker
execution. A focused follow-up measures and fixes the SVG display path without changing rule
outputs; both uniform and high-transition data must be checked before closing that acceptance.

The contributor walkthrough also found a browser-test selector that attempted to evaluate
Python-only cards in Rust. The follow-up must test only declared Rust implementations while
continuing to reject falsely claimed support. These findings remain visible rather than being
covered by the earlier positive native/worker checks.

## Follow-up local verification

The focused follow-up passes 298 pytest tests (one preserved legacy placeholder skipped),
lint, formatting, types, card/source checks, and all 14 production-build browser tests.
Python, Rust, DuckDB and PostgreSQL each pass all 71 cases with fresh matrix evidence.
The matrix CLI now fails on red cells; declared language gaps remain explicit.
The isolated contributor walkthrough and negative capability checks are recorded in
[the F4 receipt](f4-contributor-walkthrough.md).

The final full browser run measured slider-to-complete-chart DOM p95 5.20 ms for constant
data and 4.80 ms for alternating faults, with all 3998 interval subpaths verified.
Worker-only p95 was 1.90 ms. These local results supplement the retained raw cohorts in
[the latency receipt](ui-slider-latency.md); remote CI and the follow-up deployment still
need their own acceptance evidence.

The first follow-up Linux run failed full-chart p95 at 19.00 ms; its other six jobs passed.
The next optimization caches immutable parsed inputs and exact display geometry, with explicit
invalidation for shifted timer timestamps and gap-limit changes. A bounded Rust timer schedule
also removes per-interval event-buffer allocation without changing event semantics. Native Rust
passes all 71 cases and 13 tests; the definitive local web gate passes 15 browser tests with
complete-chart p95 4.10/4.30 ms and worker p95 3.50 ms. The CI retry remains pending.
