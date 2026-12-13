# Open Building Analytics contributor and agent conventions

## Toolchain

| Concern | Tool |
|---|---|
| Python | Python 3.13, uv workspace, hatchling |
| Python quality | Ruff (100 columns), pyrefly, pytest |
| Rust | edition 2021, minimum Rust 1.85, cargo fmt/clippy/test |
| Portal | Vue 3.5, TypeScript 5.9, Vite 7, SCSS, npm, tsx tests, Playwright |
| SQL | DuckDB and PostgreSQL |
| WASM tool | wasm-pack 0.15.1 (pinned by scripts/build-wasm.sh) |
| Other implementations | R, Axon/Fantom/Xeto, CDL/CXF |

## Layout

```
spec/                 schemas, roles, evaluation semantics
rules/<family>/<id>/  card.yaml, vectors/, notes.md, figures/
packages/python/      native Python and explicitly historical legacy algorithms
packages/rust/        oba-rules, oba-wasm, oba-cli
packages/sql/         native SQL and database harness
packages/r/           native R package
packages/axon/        Xeto functions and Fantom adapter
packages/cdl/         CXF/Modelica artifacts and graph verifier
conformance/          runner contract, reports and matrix
web/                  static learning portal
scripts/              repository validators and tooling
docs/                 plans, source evidence and contributor guidance
```

## Daily commands

`uv sync` installs the workspace. `make lint`, `make test`, `make conformance`, and `make web`
are the entry points. Use the package-specific commands in the Makefile when iterating.
After a JSON Schema change, run `npm --prefix web run types:generate`; `types:check` is read-only.
The production build also runs `boundary:check`, keeping fault evaluation in the WASM worker.

## Conventions

- Follow the dependencies and acceptance criteria in docs/plans; M1 precedes catalog breadth.
- One feature branch and squash-merged PR per package or rule batch; keep moves separate from
  behavior changes in review. Do not erase preexisting untracked work.
- Every implementation needs its card and all seven minimum vector kinds. Expected values must
  come from hand arithmetic, a cited source example, or a pinned independent oracle.
- Canonical rule units are SI. Legacy historical algorithms are explicitly excluded.
- Hand-write native idiomatic implementations; CDL alone may be generated from typed logic.
- Keep authored source under 500 lines. Split modules by responsibility. Preserved historical
  documents and generated artifacts may be allowlisted with a reason.
- Keep documentation in docs/ except README.md, AGENTS.md and this file's identical CLAUDE.md.
- Write original teaching prose. Never commit licensed ASHRAE PDFs or copied clause/table text.
- Pin every source witness; distinguish generated drafts, reviewed content and verified rules.
- A test passing is regression evidence; independent vectors establish conformance coverage.
- Run lint, types, tests and conformance for each language touched. Report gaps honestly.
- Keep frontend styling in SCSS; use hash routing and the Rust WASM worker for examples.
- Explain that rules are educational reference screening logic, not commissioned controls.
