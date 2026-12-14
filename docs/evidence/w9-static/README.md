# W9 static glossary and question-review bank

This isolated checkpoint depends on the frozen W5 nine-lesson handoff 71530 and its separately
approved one-paragraph 8f2e3 correction. Both originals remain untouched. No shared files were
edited, no remote action was taken and no learner-result policy was selected.

## Delivered artifacts

- `web/src/data/glossary.ts` exposes 15 typed terms from a generated, checked projection of the
  exact Vocabulary table in `spec/README.md`. That table remains the only definition authority.
- The projection records source path, exact file SHA256 and the last commit touching the file
  when its bytes match that commit. Unrelated commits do not change that identity. Dirty source
  definitions cannot acquire a false committed source URL.
- `GlossaryLink` links the first narrative body use of each term or declared plural in a lesson.
  Segmentation preserves every source character and all 14 original lesson JSON files. Glossary
  routes provide definitions, authority links, lesson context and an explicit missing-term page.
- `web/src/data/quiz-bank.json` is the static bank manifest. Two authored modules contain 28
  original questions, two per lesson. Each has a stable id, positive revision, four choices,
  review key/rationale, source locator and actual lesson/section link. All remain `authored`.
- `contracts/quiz-bank.schema.json` strictly validates the manifest and assembled bank. Source,
  lesson, section, identity and coverage checks supplement the schema. Module filenames cannot
  escape their directory. The canonical lesson examples retain their explicit semantic scope.
- `docs/quiz-review.md` and `.csv` are deterministic editorial artifacts. They include the keys
  and are not a learner results flow. `quiz:review:check` rejects missing/stale artifacts without
  rewriting them. Invalid questions fail before replacing valid review files.

No quiz player, submitted answers, learner identity, attempt history, result storage, receiver,
analytics or scoring flow was added. Pending decisions remain in
[owner-decisions.md](../owner-decisions.md). The keys support independent editorial review;
passing schema checks does not establish factual or pedagogical acceptance.

## Actual checks

- 16 Python tests pass, including invalid keys/revisions/sources/sections/duplicate identities,
  real CLI fresh/missing/stale/failing artifacts, path escape rejection and result-policy fields.
- A real temporary Git repository proves an unrelated commit leaves the authority projection
  unchanged. A dirty definition changes the projection and suppresses its committed URL.
- 22 Node tests pass; three new checks preserve exact text, first-use/plural behavior, word
  boundaries and immutable glossary data.
- 21 actual focused browser tests pass in 9.3 s: all 14 native lesson demos, existing learning
  navigation, transfer exercises, native tuning, glossary deep links/mobile/axe and lazy loading.
- The final two glossary browser tests additionally pass in 1.3 s after adding an exact rendered
  paragraph-versus-source comparison. The glossary has no serious/critical axe violation;
  first-use keyboard navigation works, all 15 terms resolve, and both themes fit 390 px.
- Production build, Vue typecheck, owned ESLint/Prettier, Ruff, explicit Pyrefly 0 errors, relative links,
  glossary projection check and actual npm quiz-review check pass. Authored files stay below 500
  lines. The 28 questions are split into two modules to preserve readable formatting.
- Screenshot captures under `/tmp/oba-w9-visual-20261214` include mobile dark glossary, desktop
  light confirmation and mobile light time lesson. The latter two were visually inspected;
  capture receipts report no body overflow or page errors. Browser/preview processes are closed.

The existing pinned W5 WASM binary is unchanged. Browser checks compare the actual native
worked-example summaries; no new numerical implementation or full conformance claim is made.
All 16 cards, 3,015 canonical vector files and 282 existing native/CDL source files match their
snapshot Git blobs. All 14 lesson JSON bytes match W5 plus the approved paragraph correction.
This does not claim remote CI/deployment or a new capacity/performance cohort.

## Prior art and licenses

The read-only sibling content/quiz-review/glossary structure was inspected at commit f2acd826…
(`source-pins.json`). Question prose, render/validation code and view presentation here are
original. No sibling question text, learner delivery behavior or receiver was copied. Original
prose/questions follow CC BY 4.0; code follows the project license. Existing source terms remain.
The source pin for each question is its declared published/original source and exact lesson
section. The glossary retains the authoritative table's exact wording as a checked projection.

## Reproduction and admission

```sh
uv sync --locked
uv run pytest -q packages/python/tests/tooling/test_static_quiz_bank.py
uv run python scripts/glossary_data.py --check
npm --prefix web run quiz:review:check
npm --prefix web run build
npm --prefix web test
cd web
npx playwright test --config playwright.lessons.config.ts
```

This checkpoint's isolated browser config owns port 4179 and never reuses the shared preview.
`w9.patch` is generated relative to W5 plus its approved correction. Apply only this delta during
admission; do not replace unrelated newer App/CDL frontend work from this snapshot. In particular,
prepend the glossary/quiz checks while preserving the admitted production `content` command's
other checks. Ignore local `node_modules`, compiled WASM and build-derived public catalogs.
Regenerate derived public content against the admitted source/matrix. If the authoritative
README changed, review/regenerate the glossary projection before its check. No package/native
version bump or card/report change belongs to this static teaching delta.

The first remote run (49317270682) exposed a shallow-checkout provenance defect:
Git history reported the synthetic PR merge commit even though all 15 definitions
and the complete specification checksum were identical. The retained initial
CI logs show the cards, Python and web failures. Source identity now uses the
explicit reviewed commit/checksum in `web/src/data/glossary-provenance.json`; the
checksum must match the current complete README or projection fails closed.
The selected commit was checked against the actual Git object before admission.
A real depth-one clone control verifies identical projection; modifying an
authoritative definition without updating its reviewed pin is rejected. Future
README changes require reviewing and updating both the pin and projection.
