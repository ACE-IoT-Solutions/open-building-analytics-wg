# Contributor guide architecture audit

Inspected 2026-12-13 against the current three-rule implementation. Scope: documentation and
read-only source inspection during final runtime/browser verification. No new rule, runtime,
card, vector or schema was added by this audit.

The previous guide described the intended workflow but omitted integration details needed for
an outside contributor to add one rule in one language. The revised
[guide](../contributing-a-rule.md) now supplies the following:

| Missing instruction | Current-state witness and correction |
|---|---|
| Supported authoring syntax | Python card loader, Rust build and portal builder parse JSON; guide requires JSON-compatible `.yaml` until those consumers are changed. |
| Exact discovery layout | Card validator uses `rules/*/*/card.yaml`; hypothetical `oba.ahu.pressure-above-limit` is placed under `rules/oba/ahu-pressure-above-limit/`. |
| Actual Python integration | Guide identifies import, `PREDICATES`, diagnostic-name map and `_predicate` preprocessing dispatch in `engine.py`. Its existing final branch is flatline-specific, so a dictionary entry alone is insufficient. |
| Current common-stage assumptions | Guide names required run-proof role and common parameter keys; adding unsupported gates or preprocessing requires an engine change, not metadata alone. |
| Concrete independent evidence | Guide supplies eight hypothetical cases with pressure/fan inputs, exact threshold and duration arithmetic, missing-role cases, gap and irregular sampling. These are explanatory instructions, not delivered vectors. |
| Other language registration | Rust build has a fixed card list, core dispatch and CLI folder mapping. SQL uses `RULES`, `ROLES`, `PARAMETERS` and native input/predicate SQL files. Exact source links are supplied. |
| One-language truth | Rust's card list and SQL registry remain unchanged for a Python-only rule; reports verify only real implementations and the new rule's other language cells remain missing. |
| Browser capability | Root implemented the actual guard: vectors exist, Rust path is present, and Rust status is not `not_implemented`. The guide now describes that guard and its explicit missing-Rust message. A Python-only contributor leaves Rust metadata empty; current matrix evidence remains a separate S7/deploy concern. |
| Generated artifacts | Guide identifies index, logic figures, card-derived portal content, schema-generated TypeScript and Rust-generated TypeScript commands; generated data is not hand-edited. |
| Complete result regeneration | Guide distinguishes temporary filtered reports from full evidence, explains corpus invalidation and provides PostgreSQL DSN/setup and package/root gate commands. |
| Review states | Guide distinguishes draft/reviewed/verified, requiring two fresh native language cells for the final state and independent source/boundary review. |

## Verification performed

- Inspected command definitions in `Makefile`, Python/Rust/SQL runner argument parsers,
  `web/package.json`, schema/type/index scripts and the named registry/dispatch sources.
- Inspected portal content discovery, then re-inspected the implemented Rust path/status guard
  and missing-Rust message before updating the one-language instructions.
- Ran `uv run python scripts/check_links.py`; all relative Markdown links resolve.
- Kept the guide below the authored 500-line limit.

The subsequent [isolated walkthrough](f4-contributor-walkthrough.md) executed the hypothetical
Python-only contribution in a temporary checkout and proved its technical path, including the
browser admission gap found and corrected. That receipt distinguishes the local evidence from
publication or deployment. The initial read-only audit itself did not claim an executed walkthrough.
