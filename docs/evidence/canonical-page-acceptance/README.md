# Canonical multi-zone rule-page acceptance

This batch closes concrete page-artifact gaps for FC01–FC15 at base
`0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385`. It does **not** close C2 or M2:
additional applicable per-rule LBNL illustrations and final public acceptance remain separate.
These are educational reference screening rules, not commissioned controls or compliance claims.

The page review found required controller context missing from the equipment figures: every
condition needs the latest mode-change time across all served zone groups, and FC06–FC15 also
needed their already-required fan proof displayed. All required bindings now have labelled
anchors and figure-data nodes. Supplied diagnostic state and aggregate mode-change time use
square controller-context markers without physical sensor leaders. The timestamp marker sits
above the mixing measurement labels so they remain distinct. Qualified coil-reference stations
retain their explicit external-location/fan-path caveats.

FC06–FC15 now include sample-by-sample tables transcribed from their frozen independent `fault`
cases, alongside the existing arithmetic and timing derivations. All fifteen notes identify
current six-language availability while preserving historical pre-native authoring accounts.
No card, parameter, equation, vector, expected output, classifier or native kernel was edited.
The current matrix remains authoritative for native support; historical draft/availability
statements in notes are retained as checkpoint provenance rather than current capability claims.

## Fifteen pages by fourteen required artifacts

The [machine ledger](page-ledger.json) records a concrete repository path for each of the
**210 page requirements**. The numbers below follow the
[original definition of done](../../plans/02-rule-catalog.md#definition-of-done-for-a-rule-page).
`V` means locally reviewed artifact/content coverage, supported by existing scoped source reviews
and unchanged corpus-bound native evidence. It does not mean a fresh source-oracle comparison,
a new six-language numerical run, field validation or public deployment.

| Rule and source artifacts | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Extra C2 dataset |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [FC01](../../../rules/g36.mzvav/fc01/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |
| [FC02](../../../rules/g36.mzvav/fc02/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | source identity gap |
| [FC03](../../../rules/g36.mzvav/fc03/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | source identity gap |
| [FC04](../../../rules/g36.mzvav/fc04/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |
| [FC05](../../../rules/g36.mzvav/fc05/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |
| [FC06](../../../rules/g36.mzvav/fc06/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | observation only |
| [FC07](../../../rules/g36.mzvav/fc07/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |
| [FC08](../../../rules/g36.mzvav/fc08/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | observation only |
| [FC09](../../../rules/g36.mzvav/fc09/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |
| [FC10](../../../rules/g36.mzvav/fc10/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | observation only |
| [FC11](../../../rules/g36.mzvav/fc11/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |
| [FC12](../../../rules/g36.mzvav/fc12/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |
| [FC13](../../../rules/g36.mzvav/fc13/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | observation only |
| [FC14](../../../rules/g36.mzvav/fc14/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | observation only |
| [FC15](../../../rules/g36.mzvav/fc15/notes.md) | V | V | V | V | V | V | V | V | V | V | V | V | V | V | pending |

1. Plain description: card summary/title and original notes describe the screening condition.
2. Why it matters: qualitative consequence, without invented savings or diagnostic certainty.
3. Applicability: own equipment, gates, state/topology and structural omission distinguished.
4. Inputs: role units, required current evidence and missing/optional behavior specified.
5. Math: authored LaTeX/symbols, typed reference graph and existing reviewed source derivation.
6. Diagrams: equipment bindings, expression graph and worked raw/confirmation timing rendered.
7. Parameters: unit/default/API bounds/default source, with original commissioning choices labelled.
8. Worked example: all **66 literal worked rows** match the frozen raw/confirmed arrays exactly;
   the ten new tables also match every CSV field and expected summary. Prior arithmetic remains.
9. False positives: sensor/binding, topology, history, uncertainty and tuning limits stay explicit.
10. Causes/checks: investigation steps avoid declaring a failed component from a screening result.
11. Variants: named public/Open-FDD differences stay visible, including FC14 edition-specific signs.
12. Provenance: registered pinned sources/locators, basis and licence; no copied licensed clauses.
13. Implementations: all six current cells verify the unchanged canonical corpus; generated code,
    highlighted code and lazy code assets remain identical to the base.
14. Vectors: **994 canonical cases** retain all seven minimum kinds and downloadable originals.

## Actual checks and limits

The production build regenerated and enriched content after the final notes. Type generation
read-only checks, domain boundary, content checks and Vue TypeScript build passed. Selected ESLint
and Prettier checks passed. The retained Vite large-chunk advisory is not a build failure and no
new performance or bundle-budget claim is inferred from this functional batch.

The [final browser receipt](_generated/final-browser-20261215.json) records **15 passed in 22.5s**,
with no failures, skips or flaky results. The owned preview was `http://127.0.0.1:4241`; its
untracked [scoped configuration](_generated/browser-config.ts.txt) is preserved as text.
The command was `npx playwright test --config canonical-review.config.ts` from `web/`.
The maintained tests exercise all required labels and controller context,
open the notes, then check desktop 1280px and mobile 390px layouts. All thirty article axe scans
have no serious/critical finding; document horizontal overflow remains absent. Every mobile case
focuses the diagram viewer and verifies horizontal arrow-key panning. Diagrams intentionally
scroll within their labelled region on narrow screens. No timing cohort was run or relabelled.

Desktop and mobile captures for FC01, FC06 and FC14 retain the changed geometry and captions.
The independent reviewer inspected FC06 desktop and FC01 mobile first, then FC14 desktop/mobile:
labels/markers remain distinct, controller context has no sensor leader, and narrow-screen
scrolling retains accessible instructions and reference-location caveats. A visible caption
word-joining defect was corrected before the final build/test repeat.

The [protected-file manifest](protected-files.json) verifies **9,607 tracked files** byte-for-byte
against the base: all package files, spec/classifiers, cards/vectors, existing native reports and
root dependency manifests/locks. The shared digest and all six implementation digests remain
unchanged. Generated canonical changes are limited to notes, equipment figure data and their
presentation digest; code, symbols, logic and vector payloads remain exact. Existing numerical
reports therefore remain applicable without restarting producers. No seven-runner invocation,
new math evaluator, source download, package release or public deployment occurred here.

The supplied copied WASM artifact is separately attributed to Root: 214 Rust crate/Cargo input
files were byte-identical to the previously accepted D1 build before copying `web/pkg` for this
functional preview. This batch did not rebuild or independently certify that artifact. The first
TypeScript attempt lacked `web/pkg`; Root resolved it by supplying the declared artifact.

Root's first binding suite retained thirteen passes and two strict-selector failures: qualified
reference groups contain both `REF` and a descriptive text label. Selecting the final text label
fixed that test selector. A later expanded test checked availability text before opening its
notes details; its interrupted failures are preserved separately, then corrected to open the
notes. Neither failure was hidden or described as an unchanged successful run.

Existing [additional LBNL acceptance](../lbnl-additional/live-acceptance.md) and
[FC13 illustration](../lbnl-illustration.md) remain observational evidence with explicit missing
assessment/binding limits. They are not five independently commissioned native verdicts or a
complete fifteen-rule dataset gate. FC02/03 bias-file source identities remain unresolved.
Full licensed Guideline 36 verification is not claimed; accepted public addenda/Open-FDD and
LBNL structural/operator witnesses retain their recorded scope. Source review is inherited from
named existing agent records, not presented as a new human review.

The implementation and local page-artifact acceptance can be admitted independently of final
C2/M2 dataset/source/publication gates. The separate full-plan audit worktree and its commits
`dd51c780` / `375b4ea1` were not modified.

## Root caption-spacing follow-up

Root independently inspected the retained desktop/mobile images and found the remaining
`keys.The outdoor` join between conditional caption spans. A separate whitespace-only
overlay inserts explicit spaces before all four optional spans. It changes no geometry,
card, vector or corpus input. A regression checks the text join. The overlay production
build and the affected FC06 desktop/mobile/axe/keyboard case pass (1 case, 2.8 seconds);
this is not relabelled as a new 15-case run. The original 15-case screenshots/receipts
remain exact. Updated FC06 images and raw checks are in `_generated/caption-spacing-overlay`.
The current admission branch will execute its final full browser suite after inheritance.
