# Browser budgets and verification

The 2026-12-18 C9 production build from committed source `7e5a3870` passes the
current size gates: the unchanged WASM is 1,142,980 gzip bytes (2 MiB limit), and
the initial application plus its transitive static imports is 164,242 gzip bytes
(300 KiB limit). Including every worker and its static imports totals 226,830
gzip bytes. These measurements use gzip level 9. Acorn parses static imports;
dynamic rule-data imports remain lazy. The retained delivery receipts are at
`/tmp/oba-ocl-crosswalk-production-20261218`.

The fifteen new OCL code/comparison links and mounted-base machine assets pass
actual production browser checks. All 942 declared machine assets match public
and production copies, and all 121 card hashes match. The seven ordinary and
eight profile reports retain their existing scientific provenance; the new UI
source commit is separately recorded in the delivery receipt. No fresh worker,
chart or general-playground timing is claimed.

The preceding `758e5d64` qualification retains its all-121-deep-link and 390px
mobile/font/keyboard/axe checks; those checks were not repeated for this metadata
change. Its 1,152,904-byte WASM measurement uses gzip level 6, while its JavaScript
measurements use level 9. The earlier blanket level-9 description was inaccurate
for WASM. Both WASM measurements have identical raw bytes/SHA; no binary shrink
is claimed. The original receipts remain untouched. Later sections retain their
earlier artifact and cohort scopes.

## Earlier qualifications

The [library/catalog admission](library-agent-integration.md) records the current
77-browser+mounted-base gate: initial script58,213gzip bytes, WASM126,834gzip
bytes, worker2000sample median/p950.20/0.30ms and chart p952.20ms constant/2.10ms
alternating. The original cohorts and5ms/16.7ms budgets remain unchanged.

The [native R package admission](r/r2/integration.md) records the current full70-browser
gate: 1,005 exact worker cases, worker median/p95 0.20/0.20ms and chart p95
2.20ms constant / 2.10ms alternating, with unchanged cohorts and budgets.
The current initial script is 56193 gzip bytes and WASM is 126834 gzip bytes.
These measurements do not establish the later general playground gate.

The [learning-foundations follow-up](learning-foundations.md) measures the current local
fifteen-condition/first-five-lesson build:54,944 gzip bytes initial script and126,578 WASM,
both within the unchanged budgets. Its67-browser suite retains the fixed worker/chart
cohorts; older measurements below describe the original slice only.

Measured locally on 2026-12-13 with the production Vite build and Playwright Chromium.

`cd web && npx playwright test` exercises actual Rust/WASM execution in a Web Worker,
deep links for all three cards, both themes, serious/critical axe checks, and absence of
third-party requests during example evaluation. The engine test independently reads the
canonical CSV inputs and expected JSON: all 71 vectors agree exactly, including summaries.

The 2,000-sample FC1 worker benchmark runs five warmup evaluations followed by 25 timed
evaluations. Median 1.80 ms; p95 2.20 ms including round-trip worker transfer, below the
5 ms budget on this machine. The browser test enforces p95 below 5 ms; CI hardware may differ.
This is a slice benchmark, not the 100,000-row / 20-rule playground acceptance test.

Production assets at this measurement:

| Asset | gzip bytes (approximate) | Budget |
|---|---:|---:|
| WASM | 96,043 | 2 MiB |
| Initial application script | 42,083 | 300 KiB |
| Worker script | 3,412 | included when engine loads |

Rule data loads in separate per-rule chunks. KaTeX HTML and Shiki syntax highlighting are
generated during the build. Font assets are local. The visual-system manifest enforces the
owner's decision to distribute original styles only; no upstream stylesheet is vendored.

The current slice includes the equipment schematic, processed-operand scrubber, symbol highlighting
and full control-event trend bands. Browser diagnostics and sparse-band evidence are recorded in
browser-diagnostics.md. Public deployment is documented in m1-live-acceptance.md. Wider-family
diagrams and cross-browser verification remain open; these measurements do not establish later
catalog or general-playground acceptance.

The final stylesheet is original OBA work; no ACE stylesheet is distributed. The final optimized
worker uses compact scalar histories and avoids unneeded per-row column copies. A prior 5.00 ms p95
boundary failure prompted that actual optimization; the unchanged 5 ms gate now passes at 2.20 ms p95.
The follow-up expands Chromium coverage to 15 checks, all passing with one worker, including exact
gap geometry and full slider-to-chart DOM updates for two 2,000-sample patterns. Their latest local
p95 values were 4.10 ms and 4.30 ms against a separate 16.7 ms budget; see ui-slider-latency.md
for the initial Linux CI failure, the subsequent input/geometry caching and exact cache invalidation.
Both-theme captures
from an actual 1440×1000 browser context are available under /tmp/oba-screenshots.

W7 root admission atop Axon20e144d: initial script gzip
64,714bytes and WASM gzip126,906bytes.
The unchanged full86-browser cohorts measure worker0.20/0.20ms and chart
p952.20ms for both patterns. Separate100,000-row/16-distinct-rule and20-job
capacity receipts retain raw frames, zero main-thread long tasks and exact
100,000-row exports;20distinct-rule acceptance remains pending. See
[playground root evidence](playground/root-integration.json).
