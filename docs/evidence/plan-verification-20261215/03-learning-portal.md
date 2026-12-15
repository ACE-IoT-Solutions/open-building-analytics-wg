# Verification ledger: learning portal

Audit base: `0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385`, 2026-12-15. [Scope and priorities](README.md).
Original requirements: [03-learning-portal.md](../../plans/03-learning-portal.md). Original checkboxes are unchanged.

Package states apply only to the explicit scope below. A verified native slice does not complete later families.

| Package | State | Concrete evidence | Scope / remaining work |
|---|---|---|---|
| W0 | verified | [Evidence](../m1-live-acceptance.md) | Scaffold/deploy and actual M1 HTTPS acceptance exist; later publications need their own receipts. Old-portal archive held. |
| W1 | partial | [Evidence](../licensing-audit.md) | Owner-approved original SCSS replaces unlicensed ACE vendor source. Shell/themes/shared components exist; retain complete route/theme/accessibility scope checks. |
| W2 | partial | [Evidence](../library-agent-integration.md) | Card-driven pipeline, types and published catalogs exist; finish explicit negative stale-reference, safe-notes and code-extraction/highlight acceptance across every added family. |
| W3 | partial | [Evidence](../m1-rule-page-audit.md) | Canonical pages and current native cohorts have receipts; complete 14-item definition, symbol/point binding, slider and exact-code/vector acceptance for every later card. |
| W4 | partial | [Evidence](../cdl-editor-layout/public/host-production/acceptance.md) | AHU/logic/timing/state views and unitary metadata figures exist; finish VAV terminal/fan-coil/plant equipment schematics and every diagram text alternative on all applicable pages. |
| W5 | verified | [Evidence](../w5-later-lessons/closure-review.md) | All 14 outlined lessons and available native transfer demos accepted by scoped closure/public receipts. Does not imply broad family kernels or C10 completion. |
| W6 | verified | [Evidence](../library/live-acceptance.md) | Search/facets/fault idea/available-column views, family pages and synthetic200-item performance evidence exist; actual catalog breadth stays C3–8. |
| W7 | partial | [Evidence](../playground/live-acceptance.md) | Local CSV/units/worker/export flow and100k-row20-distinct native workload evidenced for admitted cohorts; extend actual capability/refusal and responsiveness checks for later native families. |
| W8 | verified | [Evidence](../../../web/public/conformance.json) | Current 87-row matrix shows real per-target gaps/reasons. Public 87 receipt exists on separate evidence commit; broader kernels stay catalog requirements. |
| W9 | deferred | [Evidence](../owner-decisions.md) | Glossary remains active; learner quiz/results/receiver/analytics deferred by owner. Static question bank remains unused draft. |
| W10 | verified | [Evidence](../library-agent-integration.md) | Stable machine catalogs/schema/vector links and mounted/public agent assets exist. New catalog additions require regeneration and exact-byte checks. |
| W11 | partial | [Evidence](../web-budgets.md) | Current scope browser/axe/keyboard/worker/frame/bundle budgets have receipts; retain broad route/device/a11y and per-new-cohort performance proof. No149/162-case suite relabeling. |

## Individual feature ledger

Feature IDs count the original plan checkboxes in source order within each package. Read each alongside its package evidence and remaining scope. `partial` means the feature has unfinished scope; it does not assert that all its artifacts are absent. `verified` remains limited to the recorded corpus/revision and explicit acceptance, never future breadth.

| Feature | State | Original requirement |
|---|---|---|
| W0.1 | verified | `web/` with `package.json`, `vite.config.ts`, `tsconfig.json`, ESLint and Prettier configs. Scripts: `dev`, `build` (`vue-tsc --noEmit && vite build`), `test`, `lint`, `format:check`. |
| W0.2 | verified | Match sibling tool versions at start (Vue 3.5, TypeScript 5.9, Vite 7, `tsx --test`, Playwright); record them in `AGENTS.md`. |
| W0.3 | verified | `scripts/build-wasm.sh` following the S223 explorer: `wasm-pack build packages/rust/crates/oba-wasm --target web --out-dir ../../../../web/pkg`. |
| W0.4 | verified | `deploy.yml` builds WASM, content and the site, runs tests, then publishes to Pages. |
| W0.5 | verified | A placeholder home page deployed to `https://ace-iot-solutions.github.io/open-building-analytics-wg/` (path follows the repo name decision). |
| W1.1 | partial | Vendor `../ace-visual-system` into `web/src/vendor/ace/` with `manifest.json` (upstream revision and sha256 per file) and `scripts/check-ace-vendor.mjs` in the build, as the S223 explorer does. Host SCSS holds layout only. |
| W1.2 | partial | App shell: header, tab navigation, light and dark themes via `data-ace-theme`, hash router composable with deep links, a units toggle (SI or imperial display) stored locally. |
| W1.3 | partial | Shared components: `RuleStatusBadge`, `SourceBasisBadge`, `UnitValue` (formats a quantity in the chosen display unit from the SI value), `GlossaryLink`. |
| W2.1 | partial | `scripts/build_content.py` reads `rules/**/card.yaml`, `notes.md`, vectors and the conformance matrix and writes `web/src/data/generated/`: `rules.json` (index), one `rule-<id>.json` per rule, `sources.json`, `roles.json`, `crosswalk.json`. A `--check` mode fails on drift. |
| W2.2 | partial | TypeScript types for the generated data are produced from the JSON Schemas (`web/src/lib/generated/`), with a drift check. |
| W2.3 | partial | Math: render LaTeX with KaTeX at build time to HTML strings stored in the generated data, so the runtime ships only the KaTeX stylesheet and fonts. Keep the LaTeX source for copy buttons and screen-reader text. |
| W2.4 | partial | Code: for each rule and language, extract the implementation file named in the card and highlight it at build time with Shiki. Add grammars for Axon and Modelica if Shiki lacks them. |
| W2.5 | partial | Notes markdown is converted at build time with a fixed, safe subset (headings, paragraphs, lists, links, inline math); no raw HTML. |
| W3.1 | partial | Header: title, id, family, status badge, equipment, sources. |
| W3.2 | partial | What it detects and why it matters. |
| W3.3 | partial | Schematic with the rule's points highlighted (W4). |
| W3.4 | partial | Math block with symbol table; hovering a symbol highlights the point on the schematic and the parameter in the table. |
| W3.5 | partial | Logic diagram and timing diagram (W4). |
| W3.6 | partial | **Interactive example**: the worked-example vector plotted as trends (custom SVG, following the siblings' `TrendChart` components) with the raw and confirmed fault bands underneath; parameter sliders re-run the rule in the WASM worker and update the bands live; a scrubber shows the numeric evaluation of the expression at the selected sample. |
| W3.7 | partial | Parameters table with defaults, ranges, default source and display-unit conversion. |
| W3.8 | partial | False positives, likely causes, next checks. |
| W3.9 | partial | Variants table (from the crosswalk) with differences. |
| W3.10 | partial | Implementations: tabs for Python, Rust, SQL, R, Axon, CDL, each with highlighted code, a copy button, a link to the file in the repository and its conformance status. A missing or inexpressible implementation shows the reason, not an empty tab. |
| W3.11 | partial | Vectors: list with download links. |
| W4.1 | partial | Equipment schematics as Vue SVG components driven by data: multi-zone AHU first, then VAV terminal, fan-coil, chilled-water plant, hot-water plant, cooling tower. Each role in `spec/roles` has an anchor id on the schematic so any rule can highlight its points. Start from the artwork approach in `../ace-hmi-primer` (`AnimatedAhu.vue`) and the S223 explorer; all artwork is original. |
| W4.2 | partial | Logic diagram rendered from the S4 graph description: comparison and boolean blocks with inputs on the left and the fault output on the right. Reuse layout ideas from `../ace-cdl-explorer/web/src/lib/graphRouting.ts`. |
| W4.3 | partial | Timing diagram component: raw fault, holdoff window, confirmation delay, confirmed fault, and gaps, drawn from a vector. |
| W4.4 | partial | Operating-state diagram for the G36 AHU set, showing which fault conditions are active in which state. |
| W4.5 | partial | Every diagram has a text alternative generated from the same data. |
| W5.1 | verified | `web/src/data/lessons/*.json` and `contracts/content.md` in this repo. |
| W5.2 | verified | Lesson outline: 1. What rule-based fault detection is, and what it is not. 2. Reading an air handler: sensors, actuators and operating states. 3. Anatomy of a rule: inputs, thresholds, tolerances, gates, persistence. 4. Sensor error and why the equations carry tolerance terms. 5. Guideline 36 fault conditions as a system. 6. Time: sampling, gaps, averaging, confirmation, batch and streaming. 7. Economizers and their faults. 8. Terminal units and zones; control charts. 9. Plants: chilled water, condenser water, hot water. 10. Sensor validation: range, flatline, spike, stale. 11. From data model to rule: roles, Brick, Haystack and 223 bindings. 12. Alarm fatigue: masking, causal chains and rollup. 13. One rule in six languages: what changes and what must not. 14. Tuning, false positives and measuring rule quality. |
| W5.3 | verified | Each lesson embeds at least one live demo that reuses the rule-page interactive component. |
| W6.1 | verified | `#rules`: searchable, filterable list (family, equipment, category, required roles, status, language availability). |
| W6.2 | verified | Browse by fault idea using the crosswalk, and "rules I can run": pick the points you have and see which rules become available. |
| W6.3 | verified | Family landing pages with the source, scope and limits of each family. |
| W7.1 | partial | Upload a CSV (processed locally in the browser, never uploaded), choose equipment type, map columns to roles with unit selection and conversion to SI, choose rules, run in the worker. |
| W7.2 | partial | Results: per-rule status and fault hours, trend view with fault bands, export of results as CSV and of the mapping as JSON. |
| W7.3 | partial | Bundled sample datasets: the conformance worked examples and the curated LBNL extract. |
| W7.4 | partial | Clear statement that results are educational screening output. |
| W8.1 | verified | `#conformance`: the rule-by-language matrix from `conformance.json`, with reasons for gaps, the spec version, the upstream Open-FDD pin and the build commit. |
| W9.1 | verified | `web/src/data/glossary.ts` with typed entries and inline `GlossaryLink` on first use. |
| W9.2 | deferred | Quiz bank JSON with schema, revisions, source ids and lesson links; review-table generation and `quiz:review:check`, following the siblings. |
| W9.3 | deferred | Results receiver only if the owner chooses it (decision 7); if adopted, copy the Apps Script receiver and its permission rules from `../ace-s223-explorer/AGENTS.md` unchanged. |
| W10.1 | verified | `web/public/llms.txt` as a task index, `capabilities.json`, `agent-guide.html`, `schemas/` (rule card, vector, results), `sitemap.xml`, `robots.txt`, `site.webmanifest`. |
| W10.2 | verified | A stable machine-readable catalog: `rules.json` and per-rule JSON at fixed paths, documented in `llms.txt`, so tools can fetch rule definitions without scraping. |
| W11.1 | partial | Playwright tests for navigation, the rule page and the playground, with `@axe-core/playwright` checks as in the S223 explorer. |
| W11.2 | partial | Keyboard operation of sliders, tabs and the scrubber; reduced-motion support. |
| W11.3 | partial | Budgets: compressed WASM under 2 MiB, initial script under 300 KiB compressed, rule data loaded per page. Record measurements in `docs/evidence/web-budgets.md`. |

No numerical tests, native runners, remote workflows or publication were executed by this documentation audit. Existing receipts remain attributed to their actual authors/revisions.
