# Fan-coil schematic verification

W4's fan-coil equipment view now uses an original Vue SVG driven by the five existing FCU cards. Their eight distinct declared roles include two conditional hydronic valve commands. Sensor observations, control/status inputs and served-group history have explicit anchors and text alternatives. Coil boxes depict potential paths; their presence and actual sensor/fan arrangement require qualification. The view retains the distinction between absent hardware and a missing sample, and between own return-air evidence and zone temperature.

Canonical role buttons provide an actual keyboard selection path through RuleMeasurementContext; normalized mathematical operands are not assigned invented single-sensor meanings. The shared table extraction is separate commit f3b16c6f; the equipment feature is 1bcca9d2. Existing source diagrams remain available.

Evidence on that exact authored source:

- All five actual generated cards passed 20 Chromium cases: dark/light, 1440/390px, every role selected with Enter and cleared with Space, matching one SVG anchor and aria-pressed state. Text bounds, page overflow, mobile keyboard scrolling, zero serious/critical axe findings and zero WASM/external requests were checked.
- All 12 terminal browser cases passed after the shared table extraction.
- All 101 frontend tests, full ESLint, Vue type checking and the domain-boundary check passed. Source SSR controls cover every declared FCU role, unique IDs, missing-anchor fallback, conditional path labels and the return-air qualification text.
- An isolated production Vite build passed with the existing chunk-size advisory. Root inspected the saved FC05 dark desktop screenshot. Peer review found no source issue within this scope.

Validation used a mechanically copied ordinary directory, not another Git worktree. All 27,807 input files were copied byte-for-byte. Its WASM package was the actual previously qualified 961b package; the primary checkout's older SDK and the existing 4173/4337/4354 previews were preserved. No numerical evaluator or WASM rebuild was part of this UI feature.

This verifies the fan-coil equipment portion, not every W4 diagram requirement, a full application route replay, assistive-technology/200% zoom coverage, performance qualification or commissioned controls. These are educational reference screening views. Archive identity, source custody and peer scope are recorded separately; actual captures and the isolated production output remain retained externally.
