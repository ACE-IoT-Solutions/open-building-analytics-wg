# First OA adapter checks: preserved before further corrections

Source 147ccbb3 received an independent **source-only** review. It identified
missing notes/figure dependencies in the owned test fixture; no test was run by
that peer. Its original REVIEW.md and receipt are preserved verbatim. The exact
copy-only correction is c1ae4dfd; the prior source checkpoint remains unchanged.

At c1ae4dfd, the FIRST authorized check stages recorded:

- Focused Python protocol/metadata/profile tests: **113 passed, 13 failed**.
  Twelve failures stop on the same additional missing exact fixture dependency,
  `branch-controls/_generated/hand.json`. No detector mismatch occurred. The other
  failure is an existing cross-profile test receiving JSON Schema ValidationError
  instead of its previous semantic ValueError after the new global ID enum.
- Ruff: one unused Path import. Formatting passed.
- Full maintained Python types: **45 errors**; chiefly mixed inferred matrix
  return types and the optional language lookup. The full diagnostics are retained.
- Rust 1.85 formatting and strict oba-cli Clippy across all targets passed.
  Both actual compiled whole-file CLI poison/availability tests passed.

No positive101 evaluator cohort, source/expected regeneration, availability
application or oracle execution occurred. The synthetic report fixtures establish
mechanics only. All1,251 authority inputs and the three actual NIM/metadata-only
normative files remained unchanged. No semantic fix was applied before preserving
these first results and reporting them to Root.

`_generated/first-checks.tar.gz` retains all exact commands/logs, JUnit, peer review,
source custody and the exact used CLI binary. Its 15 safe unique regular members
were reread and checked against `_generated/manifest.json`.

SHA256: `466b2d2f904dd1ff1a78a8fd9be4416f82ce5f3de42912080a10bfa4ae7e1af5`
(3,489,363 compressed bytes). No first log or prior archive was rewritten.
