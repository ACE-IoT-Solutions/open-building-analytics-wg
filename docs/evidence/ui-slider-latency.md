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
