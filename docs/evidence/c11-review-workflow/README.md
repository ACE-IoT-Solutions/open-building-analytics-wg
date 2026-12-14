# C11 local review workflow checkpoint

This isolated delta starts at main commit `1ecc80f0b0dece0de47ef89b3c1bc2d154d25ee0`.
It implements the three explicit C11 artifacts without selecting an owner-pending governance
model: review instructions, HTML/CSV review tables and a descriptive lesson-tone check.
Nothing was copied to shared source or published.

## Review records and source status

`docs/rule-review.md` describes source-equation comparison, independent example recomputation,
default/unit/binding checks and original-prose review. It preserves the accepted public-source
basis and records bounded agent work as agent work. It never invents a human reviewer or a
quorum, credentials, independent self-review or blanket source approval. It links existing
specification states and owner holds instead of changing them.

`scripts/review_table.py` generates a standalone HTML table, CSV and source-status JSON for all
actual cards. The artifacts show identity/revision, equation/symbols, roles, applicability,
pipeline, parameter defaults/units/bounds/default sources, reviewer names/dates/scopes and exact
source-register statuses/pin kinds. Agent identities are recognized only by an explicit existing
`Codex agent` name; other identities are not inferred human. Scopes remain verbatim.

A registered source's retrieval status is not upgraded by a card review. A draft may have no
review record. A reviewed/verified claim needs a named, dated, scoped record, and an optional
explicit selector checks current M2 named-review coverage. It does not edit card state.
Malformed or stale input/output fails the CLI before replacing valid artifacts. These metadata
checks complement the existing normative card/role/source validators; they do not judge equations.

All 16 current cards have existing named agent records; the explicit `g36.mzvav.*` selector
matches 15 and passes. This confirms C11's recorded-name acceptance for the actual M2 set,
not completion of broader C2/M2 source, illustration or phase requirements.

## Descriptive tone, not automatic editorial approval

`scripts/check_learning_tone.py` follows the pinned sibling's body-sentence/negation approach.
It records its exact regex, field selection, sentence counts, flagged text and section endings.
There is no invented maximum ratio. Negation can be needed to explain a limit; an editor reads
the actual explanations and source basis. Originality is a manual review step, not a regex result.

The current-main five lessons have 16 of 75 body sentences containing a listed negation. A
read-only probe of the separately admitted W5 candidate handled all 14 lessons (51 of 215).
A separate read-only probe generated all 31 C3 card rows in an external directory; its 15 source
cards remain draft with no added reviewer records. No frozen source copy was changed.

## Actual checks and preservation

- 17 focused tests pass, including duplicate/anonymous/malformed reviewer/source metadata,
  explicit selector failure, truthful agent identity, CSV/HTML escaping, draft handling,
  actual CLI fresh/missing/stale behavior and failure-before-write.
- Source-register changes make the old table stale without promoting the card. Tone checks
  accept even an all-negation paragraph as descriptive evidence and reject malformed lessons.
- Ruff and explicit Pyrefly checks of the three Python files pass with zero errors. Relative
  Markdown links and the authored 500-line limit pass.
- All 16 cards, 3,015 canonical vector files, 306 existing native/CDL/package files, five lesson
  JSON files and the source register are byte-identical to their snapshot Git blobs.
- The new Python tooling test changes the Python corpus digest. The canonical Python report and
  matrix are explicitly pending Root regeneration after admission. Existing reports were neither
  copied nor claimed fresh. No native predicate, private codec or new FDD oracle was executed.

The SCSS source is deliberately CSS-compatible so the local Python renderer can embed a
standalone stylesheet without another toolchain. No portal styling, worker or runtime changed.
This checkpoint does not claim remote CI, a new native conformance run or a performance cohort.

## Reproduction

```sh
uv sync --locked
uv run pytest -q packages/python/tests/tooling/test_review_workflow.py
uv run python scripts/review_table.py
uv run python scripts/review_table.py --check --require-named-reviewer 'g36.mzvav.*'
uv run python scripts/check_learning_tone.py
uv run python scripts/check_learning_tone.py --check
```

The [review instructions](../../rule-review.md) cover the human/agent steps the tools cannot
establish. Generated artifacts live under `docs/review`. Regenerate them against admitted cards
and lessons after integration; do not reuse snapshot tables as evidence for later source bytes.
Owner-pending governance, result handling, archival/private naming and outreach actions remain
[unchanged](../owner-decisions.md). No automatic promotion or invented approval flow was added.
