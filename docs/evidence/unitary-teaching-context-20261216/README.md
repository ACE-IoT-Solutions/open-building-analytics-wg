# Unitary teaching context correction

Base: integration `1a722c3fb7322a4b1da427c252db9f7ba2708f1e`.

Two rule-page paragraphs still said that all native implementations and evaluation
were unavailable. That wording contradicted the separately selected FCU and SZVAV
native profile workspaces. The paragraphs now direct learners to the implementation
table and profile contracts while keeping the teaching expression labels distinct
from executable examples. No capability declaration, diagram, evaluator, import,
directive or worker endpoint changed.

Verification: all 99 frontend tests passed; Vue type checking and scoped ESLint
passed. Prettier initially requested a line wrap, which was corrected; its final
check passed. The first test attempt had 93 passes and five missing-file failures
because the sparse checkout omitted cards and CDL graphs. Those unchanged files
were checked out and the complete suite passed. Saved first results are tool-output
tails, not a claimed complete first-run transcript. Final test/lint/format logs and
the first type-check exit result are in [_generated](_generated).

Agent peer review (`/root/szvav_production_backend`) read the complete two-file
diff and this receipt. It confirmed the prose-only scope and accurate distinction
between teaching labels and availability under each native profile contract.

This is a source prose correction. Existing scientific conformance remains bound
to its original source and reports; no new scientific run, browser build, timing
acceptance, public deployment or package publication is claimed. The frozen
integration WASM and production assets were not rebuilt. Rules remain educational
reference screening logic, not commissioned controls.
