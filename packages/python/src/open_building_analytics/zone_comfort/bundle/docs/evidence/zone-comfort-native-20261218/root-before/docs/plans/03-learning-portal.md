# 03 — Learning portal

Workstream W. A static Vue site that teaches building analytics rules: every rule described,
diagrammed, with its math, a live example and code in every language. Modelled on
`../bacnet-network-calculator`, `../ace-hmi-primer`, `../ace-s223-explorer` and
`../ace-cdl-explorer`. Roadmap: [README.md](README.md).

| # | Package | Depends on | Size | Milestone |
|---|---|---|---|---|
| W0 | Scaffold, build and deploy | F1, F2 | M | M0 |
| W1 | Design system and shell | W0 | M | M1 |
| W2 | Content pipeline | W0, S1 | M | M1 |
| W3 | Rule page | W1, W2, RS2 | L | M1 |
| W4 | Diagrams | W3, S4 | L | M1 basic, M2 full |
| W5 | Lessons | W1, C2 | L | M2 |
| W6 | Rule library and browse | W3 | M | M2 |
| W7 | Playground | W3, RS2 | L | M3 |
| W8 | Conformance page | W1, S7 | S | M1 |
| W9 | Glossary and quiz | W5 | M | M4 |
| W10 | Agent-facing files | W6 | S | M2 |
| W11 | Accessibility, performance and browser tests | W3 | M | M2 |

## Stack and conventions

- Vue 3 Composition API, TypeScript, Vite, SCSS, npm. ESLint with the Vue plugin and Prettier
  (global standard; the siblings lack them, so this repo sets the example).
- Static build, `base: './'`, hash routing without vue-router, GitHub Pages from the `deploy` branch.
- All rule evaluation in the browser is done by the Rust engine compiled to WASM in a Web Worker
  (D7). No rule logic is written in TypeScript; a boundary check script enforces it.
- Content is typed data generated from cards, not free-form markdown rendered at runtime.
- No runtime network calls except the optional quiz receiver.

## Information architecture

Routes: `#learn/<lesson>/<section>`, `#rules`, `#rules/<id>`, `#playground`, `#conformance`,
`#glossary/<term>`, `#quiz`, `#about`.

## W0 — Scaffold, build and deploy

**Depends on:** F1, F2. **Size:** M. **Milestone:** M0.

- [ ] `web/` with `package.json`, `vite.config.ts`, `tsconfig.json`, ESLint and Prettier configs.
      Scripts: `dev`, `build` (`vue-tsc --noEmit && vite build`), `test`, `lint`, `format:check`.
- [ ] Match sibling tool versions at start (Vue 3.5, TypeScript 5.9, Vite 7, `tsx --test`,
      Playwright); record them in `AGENTS.md`.
- [ ] `scripts/build-wasm.sh` following the S223 explorer:
      `wasm-pack build packages/rust/crates/oba-wasm --target web --out-dir ../../../../web/pkg`.
- [ ] `deploy.yml` builds WASM, content and the site, runs tests, then publishes to Pages.
- [ ] A placeholder home page deployed to
      `https://ace-iot-solutions.github.io/open-building-analytics-wg/` (path follows the repo name
      decision).

Acceptance: push to `deploy` publishes the site; a PR build fails on a type error, lint error or
failed unit test.

## W1 — Design system and shell

**Depends on:** W0. **Size:** M. **Milestone:** M1.

- [ ] Vendor `../ace-visual-system` into `web/src/vendor/ace/` with `manifest.json` (upstream
      revision and sha256 per file) and `scripts/check-ace-vendor.mjs` in the build, as the S223
      explorer does. Host SCSS holds layout only.
- [ ] App shell: header, tab navigation, light and dark themes via `data-ace-theme`, hash router
      composable with deep links, a units toggle (SI or imperial display) stored locally.
- [ ] Shared components: `RuleStatusBadge`, `SourceBasisBadge`, `UnitValue` (formats a quantity in
      the chosen display unit from the SI value), `GlossaryLink`.

Acceptance: vendor check passes; the shell renders all routes with placeholders in both themes.

## W2 — Content pipeline

**Depends on:** W0, S1. **Size:** M. **Milestone:** M1.
Goal: cards are the single source; the site never hand-copies rule data.

- [ ] `scripts/build_content.py` reads `rules/**/card.yaml`, `notes.md`, vectors and the conformance
      matrix and writes `web/src/data/generated/`: `rules.json` (index), one `rule-<id>.json` per
      rule, `sources.json`, `roles.json`, `crosswalk.json`. A `--check` mode fails on drift.
- [ ] TypeScript types for the generated data are produced from the JSON Schemas
      (`web/src/lib/generated/`), with a drift check.
- [ ] Math: render LaTeX with KaTeX at build time to HTML strings stored in the generated data, so
      the runtime ships only the KaTeX stylesheet and fonts. Keep the LaTeX source for copy buttons
      and screen-reader text.
- [ ] Code: for each rule and language, extract the implementation file named in the card and
      highlight it at build time with Shiki. Add grammars for Axon and Modelica if Shiki lacks them.
- [ ] Notes markdown is converted at build time with a fixed, safe subset (headings, paragraphs,
      lists, links, inline math); no raw HTML.

Acceptance: editing a card and rebuilding changes the page with no edit under `web/src`; the build
fails if a card references a missing implementation file or figure.

## W3 — Rule page

**Depends on:** W1, W2, RS2. **Size:** L. **Milestone:** M1 for the three slice rules.
Goal: the page that fulfils "described, diagrammed, math shown, with examples".

Sections, in order, matching the definition of done in 02:

- [ ] Header: title, id, family, status badge, equipment, sources.
- [ ] What it detects and why it matters.
- [ ] Schematic with the rule's points highlighted (W4).
- [ ] Math block with symbol table; hovering a symbol highlights the point on the schematic and the
      parameter in the table.
- [ ] Logic diagram and timing diagram (W4).
- [ ] **Interactive example**: the worked-example vector plotted as trends (custom SVG, following the
      siblings' `TrendChart` components) with the raw and confirmed fault bands underneath; parameter
      sliders re-run the rule in the WASM worker and update the bands live; a scrubber shows the
      numeric evaluation of the expression at the selected sample.
- [ ] Parameters table with defaults, ranges, default source and display-unit conversion.
- [ ] False positives, likely causes, next checks.
- [ ] Variants table (from the crosswalk) with differences.
- [ ] Implementations: tabs for Python, Rust, SQL, R, Axon, CDL, each with highlighted code, a copy
      button, a link to the file in the repository and its conformance status. A missing or
      inexpressible implementation shows the reason, not an empty tab.
- [ ] Vectors: list with download links.

Acceptance: the three M1 pages are complete; changing a slider changes the fault bands within one
animation frame budget for a 2,000-sample vector; the numeric scrubber's values match the Python
implementation for the same vector. Risks: page length; use collapsible sections and anchors.

## W4 — Diagrams

**Depends on:** W3, S4. **Size:** L. **Milestone:** M1 basic, M2 full.

- [ ] Equipment schematics as Vue SVG components driven by data: multi-zone AHU first, then VAV
      terminal, fan-coil, chilled-water plant, hot-water plant, cooling tower. Each role in
      `spec/roles` has an anchor id on the schematic so any rule can highlight its points. Start
      from the artwork approach in `../ace-hmi-primer` (`AnimatedAhu.vue`) and the S223 explorer;
      all artwork is original.
- [ ] Logic diagram rendered from the S4 graph description: comparison and boolean blocks with
      inputs on the left and the fault output on the right. Reuse layout ideas from
      `../ace-cdl-explorer/web/src/lib/graphRouting.ts`.
- [ ] Timing diagram component: raw fault, holdoff window, confirmation delay, confirmed fault, and
      gaps, drawn from a vector.
- [ ] Operating-state diagram for the G36 AHU set, showing which fault conditions are active in
      which state.
- [ ] Every diagram has a text alternative generated from the same data.

Acceptance: all 15 G36 pages show three diagrams each with no per-rule SVG authoring beyond
highlight data. Risks: the logic layout for large rules; fall back to a nested text form.

## W5 — Lessons

**Depends on:** W1, C2. **Size:** L. **Milestone:** M2 for the first five, M5 for the rest.

Content contract follows `../ace-s223-explorer/contracts/content.md` (lessons with sections,
figures, worked examples and demos; revisioned; sources labelled).

- [ ] `web/src/data/lessons/*.json` and `contracts/content.md` in this repo.
- [ ] Lesson outline:
      1. What rule-based fault detection is, and what it is not.
      2. Reading an air handler: sensors, actuators and operating states.
      3. Anatomy of a rule: inputs, thresholds, tolerances, gates, persistence.
      4. Sensor error and why the equations carry tolerance terms.
      5. Guideline 36 fault conditions as a system.
      6. Time: sampling, gaps, averaging, confirmation, batch and streaming.
      7. Economizers and their faults.
      8. Terminal units and zones; control charts.
      9. Plants: chilled water, condenser water, hot water.
      10. Sensor validation: range, flatline, spike, stale.
      11. From data model to rule: roles, Brick, Haystack and 223 bindings.
      12. Alarm fatigue: masking, causal chains and rollup.
      13. One rule in six languages: what changes and what must not.
      14. Tuning, false positives and measuring rule quality.
- [ ] Each lesson embeds at least one live demo that reuses the rule-page interactive component.

Acceptance: lessons pass the tone and source checks; each links to the rules it explains.

## W6 — Rule library and browse

**Depends on:** W3. **Size:** M. **Milestone:** M2.

- [ ] `#rules`: searchable, filterable list (family, equipment, category, required roles, status,
      language availability).
- [ ] Browse by fault idea using the crosswalk, and "rules I can run": pick the points you have and
      see which rules become available.
- [ ] Family landing pages with the source, scope and limits of each family.

Acceptance: filtering 200 rules is immediate; every rule is reachable by deep link.

## W7 — Playground

**Depends on:** W3, RS2. **Size:** L. **Milestone:** M3.
Carries over the one useful idea from the 2023 Streamlit prototype: bring your own data.

- [ ] Upload a CSV (processed locally in the browser, never uploaded), choose equipment type, map
      columns to roles with unit selection and conversion to SI, choose rules, run in the worker.
- [ ] Results: per-rule status and fault hours, trend view with fault bands, export of results as
      CSV and of the mapping as JSON.
- [ ] Bundled sample datasets: the conformance worked examples and the curated LBNL extract.
- [ ] Clear statement that results are educational screening output.

Acceptance: a 100,000-row file runs 20 rules without blocking the interface; a privacy note states
that data stays in the browser, and a test confirms no network request is made.

## W8 — Conformance page

**Depends on:** W1, S7. **Size:** S. **Milestone:** M1.

- [ ] `#conformance`: the rule-by-language matrix from `conformance.json`, with reasons for gaps,
      the spec version, the upstream Open-FDD pin and the build commit.

## W9 — Glossary and quiz

**Depends on:** W5. **Size:** M. **Milestone:** M4.

- [ ] `web/src/data/glossary.ts` with typed entries and inline `GlossaryLink` on first use.
- [ ] Quiz bank JSON with schema, revisions, source ids and lesson links; review-table generation
      and `quiz:review:check`, following the siblings.
- [ ] Results receiver only if the owner chooses it (decision 7); if adopted, copy the Apps Script
      receiver and its permission rules from `../ace-s223-explorer/AGENTS.md` unchanged.

## W10 — Agent-facing files

**Depends on:** W6. **Size:** S. **Milestone:** M2.

- [ ] `web/public/llms.txt` as a task index, `capabilities.json`, `agent-guide.html`, `schemas/`
      (rule card, vector, results), `sitemap.xml`, `robots.txt`, `site.webmanifest`.
- [ ] A stable machine-readable catalog: `rules.json` and per-rule JSON at fixed paths, documented
      in `llms.txt`, so tools can fetch rule definitions without scraping.

## W11 — Accessibility, performance and browser tests

**Depends on:** W3. **Size:** M. **Milestone:** M2.

- [ ] Playwright tests for navigation, the rule page and the playground, with
      `@axe-core/playwright` checks as in the S223 explorer.
- [ ] Keyboard operation of sliders, tabs and the scrubber; reduced-motion support.
- [ ] Budgets: compressed WASM under 2 MiB, initial script under 300 KiB compressed, rule data
      loaded per page. Record measurements in `docs/evidence/web-budgets.md`.

Acceptance: no serious axe violations; budgets met or the exception recorded with a reason.
