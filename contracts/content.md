# Learning content contract

Original lesson prose lives in `web/src/data/lessons/*.json`. The normative shape is
[`contracts/lesson.schema.json`](lesson.schema.json); `scripts/validate_lessons.py`
checks its source, role, section and native-demo references during portal builds and `make cards`.
This adapts the sibling S223 explorer's lesson/section/evidence structure to rule screening.

Each lesson has a stable filename/id, positive revision, title, summary, source ids and ordered
sections. Section ids are globally unique. Deep links use `#learn/<lesson>/<section>`.
Each lesson includes a figure with a text alternative, independently explained worked arithmetic
and at least one live demo. The demo references a canonical rule id and reuses the rule page's
`InteractiveExample`; its native WASM worker produces all evaluated outcomes. Rule payloads load
only when a reader opens a demo. Teaching prose is escaped text, never runtime HTML or markdown.

Sources resolve to the pinned registry. State membership is generated from canonical cards,
including the `all-known` presentation token; this is a reading aid, not a classifier or added
state-input requirement. The explicit classifier equations and topology limits remain in the
[operating-state contract](../spec/operating-state.md). Original figures and arithmetic are
CC BY 4.0 under the project's content license. Upstream source terms remain unchanged.

`authored` means original content has been written; `reviewed` requires a recorded source,
arithmetic and presentation review. Passing schemas alone does not establish review. Meaningful
changes increment the lesson revision and update its evidence. Lesson evidence and runtime
conformance are separate: a lesson does not imply verification of a whole guideline or field
performance. Further lessons, glossary and quiz banks retain their own acceptance gates.

Governance and quiz-result handling await the owner's alternatives. This contract does not select
a quiz storage policy, analytics service or receiver.

Later lessons add authored `flow` and `control-chart` figures. These carry bounded layout data
and literal illustrative values, not executable predicates. Renderers may position points and
bands; they do not infer a finding from them. Flow node ids/positions are unique and edges must
resolve. Chart values must be finite, inside a declared axis, with an ordered displayed band.
Terminal and plant demos explicitly transfer the generic sensor exercise and claim no new
family kernel. Optional section `sourceRefs` identify a locator within a declared lesson source.
The six-target lesson points to current generated capability evidence instead of embedding
availability counts. Synthetic labeled tuning arithmetic is separate from native execution and
makes no field-accuracy claim. These additions preserve the original five lesson documents.

The W9 glossary is a checked presentation projection of the exact Vocabulary table in
`spec/README.md`; that table remains authoritative. `web/src/data/glossary.ts` exposes typed
entries from the generated projection. First-use links segment lesson body text without changing
its characters or the authored lesson JSON. They do not add a second definition or a fault rule.

The static quiz bank is `web/src/data/quiz-bank.json` plus its listed question modules. Its schema
is `contracts/quiz-bank.schema.json`. IDs remain stable; meaningful changes increment question
revision, and changed bank content increments bankVersion. Each authored item has four choices,
a key, rationale, source locators and an actual lesson-section link. Keys are editorial review
material, not a learner scoring flow. `npm --prefix web run quiz:review` generates the Markdown
review table and CSV under docs; `quiz:review:check` is read-only and rejects stale artifacts.
No quiz player, learner response storage, receiver, analytics or result policy is implemented.
