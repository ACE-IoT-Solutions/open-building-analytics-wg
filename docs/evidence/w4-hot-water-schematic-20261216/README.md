# Hot-water cohort schematic

Source d6506ff7 adds original SVG artwork to the five actual AIRCx hot-water
measurement contexts. Eight declared roles distinguish fixed observation and
command cohorts, optional supplied target cohorts and operation qualification.
The drawing infers neither individual sensor stations nor cohort member counts.
The shared binding table retains its original defaults for terminal/fan-coil pages.

The isolated source copy has 31,237 byte-checked files and the actual qualified
351c WASM package; all 14 binding source files match that package's qualification.
Types, lint, formatting, boundary checks, 103 frontend tests and static Vite compile
pass. Final browser first attempts pass 20 hot-water, 20 fan-coil and 12 terminal
cases: both themes, 1440/390 widths, keyboard role selection/clear, strict transformed
SVG text bounds, mobile scrolling, zero serious/critical axe findings and no WASM
or external requests in these actual measurement-context fixtures.

The initial 20 browser cases failed a copied geometry checker: getBBox returned
local coordinates inside translated groups. The corrected checker transforms all
four corners into root viewBox coordinates without relaxing bounds. The original
results/traces remain. Independent source review also corrected the illustrative
pump direction and clarified cohort-level units before final qualification.

[Receipt](receipt.json), [stages](quality-stages.json) and
[read-only peer review](peer-review.md) retain these exact scopes. The portable
archive is `/tmp/oba-w4-hot-water-schematic-evidence-20261216.tar.gz`, SHA256
`458219bb5cf91b0366f9ea2c5e8a91ff9de73368bdec20021f453523eed6a6f3`:
35,505,999 bytes, 13,628 safe unique regular members, all reread and hashed.
It includes actual source, SDK, static build, screenshots, first traces and logs.

This proves the SVG feature and static compile, not new numerical conformance,
full rule-route/browser acceptance, screen-reader or 200% zoom acceptance, deployment
or all W4 equipment. Chilled-water and cooling-tower schematics remain pending.
These are educational screening references requiring commissioning and validation.
