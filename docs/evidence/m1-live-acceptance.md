# M1 live deployment and acceptance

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

## Why the first receipt was insufficient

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
complete-chart p95 4.10/4.30 ms and worker p95 3.50 ms. Remote results follow below.

## Follow-up remote CI

[PR4](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/4) was squash-merged
as `cd88a0b8c1b659c471db80bf22317985905b4814` after
[all seven CI jobs passed](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49144188581).
The unchanged full-chart budget passed at p95 6.80/6.00 ms, and worker p95 was 3.80 ms.
[All seven main-branch jobs also passed](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49144413280):
chart p95 9.40/5.50 ms, worker p95 3.20 ms. Both runs passed all 15 browser checks.
Raw PR cohorts and artifact provenance are retained in the latency receipt.

## Deployment worker-budget failure

[The follow-up deployment](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49144441888)
blocked publication of `cd88a0b` because the unchanged worker gate measured median3.60ms/p955.70ms,
above5ms. Full-chart p95 passed at9.40/9.30ms; the other14 browser checks and preceding native gates
passed. The public site therefore remains on `7619ed1`. Passing PR and main CI did not provide
enough worker performance margin. A further native allocation optimization, fresh CI/deployment
and actual public-URL checks remain necessary before accepting M1.

## Native allocation follow-up: local verification

The [allocation diagnostic](native-worker-allocations.md) records the shared compact-row fold,
compiled role/settings bindings, direct diagnostic buffers, consuming batch finalization and
checked WASM typed-array conversion. Public streaming APIs and handwritten predicates are unchanged.
All16 Rust tests, clippy, Rust1.85 and native/compiled-WASM71-case checks pass.

The definitive production-browser gate passes all15 tests, including full Python diagnostic parity,
cache invalidation and exact gap geometry. The unchanged worker cohort measured median0.20ms/p950.50ms;
full-chart p95 was2.20ms constant and2.10ms alternating. The [raw local cohorts](native-worker-browser-local.json)
retain all25 worker samples and15 samples per chart pattern, source digest and receipt hashes.
This supplies headroom for the next Linux CI/deployment attempt; it does not pre-accept that attempt.

## Native allocation follow-up: Linux PR acceptance

[PR5](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/5) was merged as
`20253be61100e20afaf641cf15a630e8cb5e2b68` after
[all seven CI jobs passed](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49146298403).
Worker median0.70ms/p951.30ms meets the unchanged5ms gate; chart p95 was9.70/6.70ms against16.7ms.
All15 browser checks passed. The [raw Linux cohorts](native-worker-browser-ci.json) retain all25 worker
samples and15 samples per chart pattern with artifact16690106374's digest and source revisions.
Successful deployment and public-URL checks are still required to close M1.

## Successful optimized deployment and public worker

[The optimized deployment](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49146551052)
published `20253be61100e20afaf641cf15a630e8cb5e2b68` after its full gate passed:
298 pytest tests/one preserved skip, native checks and all15 browser checks. Its worker p95 was1.30ms;
chart p95 was4.90/3.60ms.
[All seven main-branch CI jobs also passed](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49146531817)
at this revision.

The [new public-URL receipt](m1-live-acceptance-20253be.json) confirms the deployed commit, all three
cold deep links, exact71-case worker outputs, pressure-boundary interaction, nine green native cells,
three byte-exact CSV downloads, accessible license and no page errors. The public worker's unchanged
2,000-sample cohort (five warmups/25 timed calls) measured median0.30ms/p950.40ms, with exact expected
elapsed-time summary. Cold page timings include network/initialization and are separately retained.
The [public chart receipt](m1-public-ui-20253be.json) records four passing checks against that exact
deployed commit. Both2,000-sample chart cohorts measured median1.90ms/p952.30ms under the unchanged
five-warmup/15-timed-change16.7ms gate. Every native interval, all three rules' oversized gaps,
same-length shifted timer events and gap-limit invalidation passed.

The public test copy changes only three navigation prefixes and disables the local preview server;
fixture data, native implementation, viewport, timing cohorts and assertions are unchanged. The
receipt preserves the reversible source/copy hashes, raw samples and protocol. An initial runner
setup error executed no tests and no browser cohort; the project-pinned CLI then ran once successfully.

## M1 accepted; broader work continues

M1 is accepted at `20253be61100e20afaf641cf15a630e8cb5e2b68`: the three pages are deployed,
Python/Rust/SQL matrix cells are green, all71 independent cases pass, numeric diagnostics agree,
and worker/full-chart budgets pass locally, in Linux CI/deployment and on the public site. Earlier
failed gates remain recorded above. M2's remaining13 G36 conditions, other native languages, catalog
families, lessons, playground, oracle datasets and releases remain incomplete. This milestone does
not close the overall workplans.
