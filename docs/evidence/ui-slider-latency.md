# W3 slider-to-chart latency

Measured 2026-12-13 on the production Vite build in local Playwright Chromium, viewport 1440×1000. The actual pressure-error slider drives the actual Rust worker and Vue chart. An intercepted rule-content module supplies an isolated, hand-derived 2,000-row fixture; repository cards, vectors and evaluators are unchanged.

Each cohort starts input changes at requestAnimationFrame, warms up five times, then records fifteen alternating 25/55 Pa changes. A MutationObserver timestamps callback entry and synchronously verifies the complete raw and confirmed SVG geometry and colors before accepting that timestamp. JavaScript cannot mutate the DOM concurrently during validation. This measures input dispatch through worker evaluation and complete chart DOM update; it does not measure compositor paint or physical display refresh. The fixed acceptance budget is p95 <16.7ms, independent of the existing worker-only <5ms gate.

Pressure is 200 Pa and setpoint250 Pa; smoothing and confirmation are0. At25 Pa, the constant fan100 fixture faults throughout, while fan90/100 alternating each minute faults only on odd intervals. At55 Pa both become false. All1999 intervals are60s; the final observation contributes no elapsed time.

| Renderer / cohort | Median ms | p95 ms | Result |
| --- | ---: | ---: | --- |
| Original3998 SVG rectangles; constant |23.70|28.70|Failed |
| Contiguous same-color rectangles; constant |4.00|4.20|Passed |
| Contiguous same-color rectangles; alternating |11.60|15.90|Passed with narrow margin |
| Final bounded paths; constant, first cohort |4.70|5.10|Passed |
| Final bounded paths; alternating, first cohort |4.70|5.00|Passed |
| Final bounded paths; constant, full regression |4.80|5.50|Passed |
| Final bounded paths; alternating, full regression |4.70|5.10|Passed |

There was one cohort per pattern per renderer; the final full-suite run repeated the two unchanged tests as regression coverage. No threshold was relaxed. Raw final regression samples and mutation counts are retained in [ui-slider-latency-results.json](ui-slider-latency-results.json). Earlier receipts remain under `/tmp/oba-ui-latency`; initial bounded-path summary comes from its first test output, with the later full-suite raw samples retained durably here.

The final display model retains every native interval, including explicit oversized-gap records. Rendering groups closed rectangular subpaths into at most three native colors per band, totaling six SVG nodes. It does not merge, sample or round interval geometry, classify faults, or alter native verdicts. Both fixture patterns validate3998 exact rectangular subpaths, matching colors independently for all1999 slots in each band, and690 total elapsed-time width per band. The real sparse-timer vectors verify confirmed fault width against expected fault seconds. All three rules' gap vectors verify each oversized gap's exact start and elapsed width in both bands, including gray gaps beside other gray intervals.

Verification: production build, ESLint, formatting and all14 browser tests passed. The unchanged browser worker gate also passed all71 native vectors, median1.60ms/p952.00ms. Local measurements provide evidence for this environment; CI and deployed-browser performance require their own executions.

## Linux CI finding

[PR4's first CI run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49143238536)
at `40932e9b3fe62f67e06e086c15d551b4fa912133` failed the unchanged full-chart budget:
constant median12.80ms/p9519.00ms; alternating median12.80ms/p9515.60ms. The worker gate
passed all71 cases with median2.90ms/p954.80ms. The other six jobs passed. This is a real
performance failure, not an accepted exception; local results alone do not close W3.
The follow-up targets repeated transport preparation and chart geometry computation while
preserving the test cohorts, exact intervals and acceptance thresholds.

## Linux CI acceptance after caching

[The next CI run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49144188581)
at `28f97d4a3abc0575c89e1db9cd82557f88d964b1` passed all seven jobs. All15 browser checks
passed: constant full-chart median4.80ms/p956.80ms; alternating median4.60ms/p956.00ms;
worker median3.00ms/p953.80ms. Both original budgets and measurement cohorts are unchanged.
The raw15-sample cohorts were downloaded from artifact16689002731 and retained under `linuxCi`
in the JSON receipt, with its artifact digest and head commit. Exact geometry, shifted timer
events, gap invalidation and all71 independent WASM vectors passed in the same build.

## Immutable input and geometry caches

The follow-up removes repeated main-thread preparation identified in source review: every slider
change previously reparsed2000 timestamps and converted10000 role values through deep reactive
rows. Inputs are now computed once per immutable selected example; worker requests still clone
those arrays, so cached buffers remain attached. Native results use shallow snapshots. The chart
reads immutable rows without per-cell reactive tracking, keeps stable role names, caches signal
geometry separately, and reuses exact interval commands only when every timestamp, origin, span
and gap limit matches. Changed native verdicts still regroup all3998 subpaths by their colors.
No evaluator logic is added to TypeScript. This is a code-path diagnosis supported by measured
end-to-end improvement, not a claim of a sampled CPU profile.

| Follow-up local cohort | Median ms | p95 ms |
| --- | ---: | ---: |
| Input/geometry caches; constant, first fresh build |2.20|2.30|
| Input/geometry caches; alternating, first fresh build |2.20|2.30|
| Final `make web`; constant |2.30|4.10|
| Final `make web`; alternating |2.60|4.30|

An intermediate unchanged14-test regression suite also passed (constant p952.40ms, alternating
p952.30ms). The definitive final gate rebuilt the frozen native binding with its stack-backed timer
events, then passed all15 browser tests. Its worker-only71-vector check measured median1.70ms /
p953.50ms. First and definitive final cache cohorts are retained as new nested objects in the raw
JSON; the earlier renderer cohorts remain unchanged. A test command issued before a successful
rebuild used the old distribution and is excluded from evidence for the cache change.

The additional regression uses the existing FC1 `sparse-mode-expiry` vector. Changing mode delay
180→120 shifts the interior native timestamp120→60 while timeline length remains3: each band
must change gray276/orange414 plot units to gray138/orange552. Setting maxGapSeconds100 then
removes the synthetic event across the300-second gap and renders one exact gray690-unit interval
per band. This verifies both same-length timestamp invalidation and gap-limit invalidation.

There were **zero changes** to the latency fixtures, five warmups, fifteen timed changes, p95
calculation or16.7ms/5ms thresholds. Production build, type/schema/domain checks, unit tests,
ESLint and formatting passed through `make web`. The exact interval/gap assertions remain active.
The Linux retry is pending; the earlier19ms CI failure remains part of this receipt and is not
superseded by a claim of remote success.
