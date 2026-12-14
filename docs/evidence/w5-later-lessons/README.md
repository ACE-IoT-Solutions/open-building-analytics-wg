# W5 later lessons: isolated authored checkpoint

This checkpoint adds the remaining nine W5 topics to the five existing lessons at
`39c55e437567ea442a628726a8dcb236dd68010f`. It changes teaching content, additive lesson
schema/validation and presentation only. Nothing was copied into the shared checkout or published.
All nine retain `authored` status; independent editorial review is a separate decision.

| Topic | Native demo | Explicit scope |
| --- | --- | --- |
| Time | FC1 | Held intervals, gaps, independent versus legacy banks, confirmation and control events |
| Economizers | FC6 | Current thermal ratio, averaged separation and current flow bindings |
| Terminal units | Flatline | Transfer exercise; illustrative fixed band is not fitted VPACC |
| Plants | Flatline | Transfer exercise; chilled/condenser/hot-water context, no plant diagnosis |
| Sensor validation | Flatline | Range/spike/stale questions distinguished from the implemented scalar rule |
| Data bindings | FC14 | Qualified stations, semantic classes, units, proof and state contracts |
| Alarm fatigue | FC1 | Persistence, masks, investigation hypotheses and scoped rollup |
| Six languages | FC1 | Native ownership and links to current generated capabilities/matrix |
| Tuning and quality | FC1 | Native boundary exploration; synthetic confusion matrix and coverage |

The tuning arithmetic is original: TP = 4, FP = 1, FN = 2, TN = 3 yields precision 4/5 = 80% and
recall 4/6 ≈ 66.7%. These labels establish no field accuracy. The browser changes the frozen FC1
pressure-boundary allowance 25 → 24 → 25 through the keyboard and observes native
pass 0 → fault 60 → pass 0 fault seconds. It does not implement a threshold formula in TypeScript.

## Presentation and validation

The additive schema permits optional section source locators and bounded flow/control-chart
figures. `LessonFigure.vue` positions authored values only. It never classifies a plotted point.
Flow identities, positions and edge references are checked; charts require finite values and a
finite enclosing axis. Both forms provide text alternatives. Mobile regions retain native 14 px
text, horizontal keyboard panning and a bounded body layout.

The old first-five JSON files are byte-identical. The byte audit also checks all 16 cards,
3,015 canonical case/input/expected files and 281 existing native source files against Git blobs.
No fixture oracle, rule parameter, source register, classifier, numerical kernel, worker,
`InteractiveExample.vue` or canonical conformance report changed. Build-derived public catalog
metadata was excluded from this handoff and restored in the isolated checkout.

## Source read scope

`source-pins.json` records exact read witnesses and existing registry hashes. Neither PDF is
redistributed. Government report descriptions are limited to these sections:

- NISTIR 6964 §4.1.1/§4.1.3: control-chart and VPACC/CUSUM context; the fixed band here is original.
- NISTIR 7365 §3.1/§3.2 and §4.1: interfaces/investigation and parameter-tuning context.
- Buildings 13.0.1 commit 3a406989…: ChillerPlant package documentation and the
  TwoRoomsWithStorage model documentation provide physical loop context, not fault kernels.
- The canonical OBA semantics, operating-state contract, role register and FC1/6/14/flatline
  cards supply the existing package behavior and binding limits. Published source attribution
  remains in those cards. New prose does not quote licensed guideline clauses.

Reading these selected passages does not claim a whole-report or whole-library review.

## Actual checks

- 14 lesson schema/source/role/native-demo references valid ; 13 new Python structural tests passed.
- Vue typecheck, owned ESLint/Prettier and Ruff passed. Repository Pyrefly reported 0 errors
  with its existing 2 ignored diagnostics. Authored files satisfy the 500-line limit.
- 19 Node tests passed. The pinned local Rust source was rebuilt with wasm-pack 0.15.1.
- 19 focused actual-browser checks passed in 8.4 s: all 14 native worked-example summaries,
  per-lesson serious/critical axe checks, lazy rule/worker loading, both-theme mobile routes,
  keyboard chart panning, transfer/quality limits and the native tuning boundary.
- Four screenshots at 1440/390 px were captured under `/tmp/oba-lessons-visual-20261214`.
  The terminal and plant mobile captures were visually inspected: readable text, bounded pan
  region and no body overflow. The capture receipt reports no page errors.

Commands, from this isolated root:

```sh
uv sync --locked
uv run pytest -q packages/python/tests/tooling/test_lesson_figures.py
uv run python scripts/validate_lessons.py
bash scripts/build-wasm.sh
npm --prefix web ci
cd web
npm run build
npm test
npx playwright test --config playwright.lessons.config.ts
```

The isolated Playwright config owns port 4178 and uses the freshly built distribution; it cannot
reuse the shared preview. This is a functional checkpoint, not a new portal performance cohort,
remote CI or deployment claim. Parent integration must regenerate derived content and rerun its
own gates against the admitted metadata. W9 glossary/quiz-bank artifacts remain a separate
handoff. No result storage, scoring flow, receiver, analytics or governance choice was added.
