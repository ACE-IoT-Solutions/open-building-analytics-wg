# Reviewing a rule card

A review records what a second reviewer actually checked. It does not establish commissioned
controls, field accuracy or general compliance with a guideline. Read the
[content source policy](content-source-policy.md) before consulting or quoting a source.
The [specification](../spec/README.md) defines card states; owner choices about working-group
governance remain [pending](evidence/owner-decisions.md).

## Draft to reviewed

1. Record the stable card id/revision, exact card/vector bytes and source witnesses you will use.
   Read the source register status as written. Retrieval, a valid URL or a hash pin alone does
   not establish content review. A scoped card review does not silently review an entire source.
2. Locate each governing equation and applicability condition in the cited source/version.
   Use approved public addenda or pinned representative implementations within their actual
   scope; do not invent full-guideline review or impose a licensed-copy prerequisite.
   Check inequality direction and inclusiveness, signed differences, error terms, current versus
   processed operands, eligible states and every gate. Keep distinct upstream variants explicit.
3. Recompute the worked fault example by hand before consulting the implementation output.
   State the operands at every sample, window coverage, raw and confirmed values, eligible
   intervals and summary durations. Use an independent documented oracle where the profile
   explicitly requires one; identify its source and limits rather than relabeling it hand work.
4. Trace each default to its stated source and locator. Verify canonical units, conversion
   boundaries, bounds, sensor placement and commissioned assumptions. An original illustrative
   default stays labeled original; a source implementation is not automatically a standard.
5. Compare logic, LaTeX and symbols. Read roles and binding qualifications alongside the equipment
   and timing diagrams. Check missing/unknown evidence and optional-input behavior. Confirm the
   explained limits and next checks are supported by the card and vectors.
6. Read the prose and figures for originality. Use original explanations and artwork with precise
   attribution; do not copy protected guideline tables, clauses or screenshots. Review any short
   quotation and its terms explicitly. Automated lexical checks cannot certify originality.
7. Record the actual reviewer name or agent identity, date and bounded scope in `reviewers`.
   Identify agent reviews as agent reviews. Preserve historical authorship and limitations; do
   not invent a person, practitioner credential, independent self-review or human approval.
   The scope should identify the reviewed equation/default/source and example evidence.
8. Only after the review findings are resolved, a maintainer may make the explicit status edit
   permitted by the specification. These local tools never change card status. Native conformance
   and the additional `verified` requirements remain separate; a passing table is not promotion.

A new interpretation, changed default, revised vector or expanded review scope needs an explicit
revision/evidence update. Preserve earlier receipts so readers can distinguish pre-native hand
work, later runtime checks and historical superseded artifacts. Reviewer identities are records
of work performed, not an invented working-group governance or approval hierarchy.

## Local review artifacts

```sh
uv run python scripts/review_table.py
uv run python scripts/review_table.py --check
uv run python scripts/review_table.py --check --require-named-reviewer 'g36.mzvav.*'
uv run python scripts/check_learning_tone.py
uv run python scripts/check_learning_tone.py --check
```

Run the existing card, role and offline source validators before review; they remain the
normative structural checks. The HTML and CSV under `docs/review` cover every actual catalog card. They expose equations,
inputs, parameter units/defaults/bounds, recorded reviewers and source locators/status/pin kinds.
`source-status.json` preserves register statuses and per-card reviewer scopes without upgrading
either. The explicit selector checks the C11 M2 named-reviewer acceptance for the chosen cards;
a selector matching nothing fails. Draft cards may honestly have no review record. A card already
claiming reviewed or verified must have a named, dated, scoped record.

The lesson audit follows the sibling's descriptive sentence/negation approach and records section
endings. Its field list and regex are explicit. Negation is sometimes necessary to state a limit;
there is no invented maximum ratio or automatic tone approval. Inspect the quoted sentences,
physical explanations and teaching purpose yourself. The audit covers authored lesson body text,
not a plagiarism corpus or licensed source comparison.

Malformed input and stale artifacts fail read-only checks. Regenerate after an approved metadata
or lesson change and review the resulting diff. None of these commands fetches source documents,
runs fault predicates, computes new oracle arrays, promotes reviews or implements an owner-pending
quiz receiver, learner policy, governance decision or outreach action.
