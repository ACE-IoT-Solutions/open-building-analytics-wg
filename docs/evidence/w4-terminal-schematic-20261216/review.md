# Terminal schematic verification

The W4 terminal view now maps the nine distinct roles declared across the three VPACC cards onto an original terminal/served-zone SVG. Controller evidence and qualified air references have distinct symbols. References do not assert exact coil ports; the prose retains commissioning, topology and occupied-truth constraints. Unknown future roles have an explicit unplaced-binding list. Selected roles are highlighted, and each rendered diagram has unique accessible identifiers and a role-specific text alternative.

This completes only the terminal schematic portion of W4. It does not establish all six equipment views or rule conformance. The rules remain educational reference screening logic, not commissioned controls.

Verification on the e3e83ea6 baseline plus this UI change:

- Full frontend suite: 100 passed, zero skipped.
- Full frontend ESLint, Vue type checking and domain-boundary check passed.
- All 12 isolated Chromium cases passed: three actual generated VPACC cards, dark/light themes, 1440/390px widths. They check role/highlight counts, SVG text bounds, no page overflow, mobile keyboard scrolling, no serious/critical axe findings, and no WASM/external requests. Screenshots were retained; Root inspected the light reheat desktop capture.
- Isolated production Vite build passed with the existing chunk-size advisory. It reused the retained a90 WASM through a read-only dependency link; no native evaluation or WASM rebuild was part of this UI change.
- An earlier Vite readiness probe timed out because the sparse checkout had no root index; the dedicated fixture URL corrected readiness. Earlier full-suite attempts lacked sparse checkout inputs; hydrating unchanged rules/spec/CDL inputs resolved those setup failures. First logs are preserved separately.

The dedicated browser config serves an isolated development fixture on port 4351. Its spec is outside the default production browser directory. These checks do not claim a complete production browser run, performance qualification or browser coverage for other equipment views. The current 4337 preview and user 4173 preview were not replaced.

Portable evidence archive identity and member custody are recorded in receipt.json. The isolated production output remains at /tmp/oba-w4-terminal-production-build-20261216; its manifest is included in the archive. No source oracle or expected numerical result changed.

Peer review found that the first fixture injected a highlight but real VPACC math symbols identify normalized operands rather than individual sensor roles, so that fixture did not establish user reachability. The corrected view provides toggle buttons for actual declared roles in the role table; Enter/Space selects or clears the matching diagram anchor. It does not assign normalized operands to invented single-sensor locations. The corrected fixture injects no selection: each of its 12 cases starts with zero highlights, activates every actual role by keyboard, checks exactly the corresponding anchor and aria-pressed state, then clears the selection with Space. All 12 passed, as did refreshed full frontend100 tests, lint, types and an isolated production build. The first archive remains unchanged; role-selection-receipt.json records the separate correction evidence.
