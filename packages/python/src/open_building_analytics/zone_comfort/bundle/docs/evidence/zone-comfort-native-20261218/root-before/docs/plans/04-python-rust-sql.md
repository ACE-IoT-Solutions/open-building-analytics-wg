# 04 — Python, Rust and SQL implementations

Workstreams PY, RS and SQL. These three languages carry the M1 vertical slice and reach every rule
first. Roadmap: [README.md](README.md). Spec: [01-rule-spec-and-conformance.md](01-rule-spec-and-conformance.md).

| # | Package | Depends on | Size | Milestone |
|---|---|---|---|---|
| PY0 | Package skeleton and core | F1, S3 | M | M1 |
| PY1 | Slice rules and conformance runner | PY0, S5 | M | M1 |
| PY2 | G36 AHU set | PY1, C2 | L | M2 |
| PY3 | Open-FDD family and differential test | PY2, C3 | XL | M4 |
| PY4 | Compatibility interface and legacy migration | PY1 | M | M2 |
| PY5 | Remaining families | PY2, C4–C9 | L | M5 |
| RS0 | Reuse decision and crate layout | F1, S3 | S | M1 |
| RS1 | Kernel and slice rules | RS0, S5 | L | M1 |
| RS2 | WASM binding and worker contract | RS1 | M | M1 |
| RS3 | G36 AHU set | RS1, C2 | L | M2 |
| RS4 | CLI, streaming API and remaining families | RS3 | XL | M4–M5 |
| SQL0 | Dialect, input contract and harness | F1, S3 | M | M1 |
| SQL1 | Slice rules | SQL0, S5 | M | M1 |
| SQL2 | G36 AHU set | SQL1, C2 | L | M2 |
| SQL3 | Open-FDD family alignment | SQL2, C3 | L | M4 |
| SQL4 | Remaining families | SQL2 | L | M5 |

## Shared rules for all implementations

- One file per rule, named by rule id, readable on its own. The rule page displays this file.
- The predicate in code reads like the card's math: same symbol names, same order of terms.
- Shared pipeline stages (gate, holdoff, smoothing, confirmation, coverage) are library functions
  with the names used in `spec/semantics.md`.
- No unit conversion inside a rule. No hidden defaults: defaults come from the card.
- Each package embeds or reads card metadata so parameter names and defaults cannot drift; a check
  in CI compares them.

---

## Python

Package `open-building-analytics`, import name `open_building_analytics`, in `packages/python/`.
uv, hatchling, Python 3.13, ruff, pyrefly, pytest. Dependencies: numpy and pandas only for the core;
pydantic for card models.

### PY0 — Package skeleton and core

**Depends on:** F1, S3. **Size:** M. **Milestone:** M1.

- [ ] `src/open_building_analytics/core/`: `timebase.py` (held intervals, gaps), `gates.py`,
      `confirm.py`, `smoothing.py`, `result.py` (`RuleResult` with series and summary), `status.py`.
- [ ] `src/open_building_analytics/cards.py`: pydantic models for the card, loaded from packaged
      card data (cards are copied into the wheel at build time by a hatch build hook).
- [ ] Public API: `run(rule_id, frame, params=None) -> RuleResult`, `list_rules()`,
      `describe(rule_id)`. Input frame is indexed by UTC timestamp with role-named columns.
- [ ] Unit tests for each pipeline stage against the numeric examples in `spec/semantics.md`.

Acceptance: stage tests pass; pyrefly and ruff clean.

### PY1 — Slice rules and conformance runner

**Depends on:** PY0, S5. **Size:** M. **Milestone:** M1.

- [ ] `rules/g36/mzvav/fc01.py`, `fc04.py`, and the sensor flatline rule.
- [ ] `python -m open_building_analytics.conformance --rules <glob> --out results.json`.
- [ ] pytest parametrised over vectors so failures name the rule and case.

Acceptance: all slice vectors pass at Level 2.

### PY2 — G36 AHU set

- [ ] FC1–FC15 with averaged inputs, operating-state determination in
      `core/operating_state.py`, and tests for the state logic on its own.

Acceptance: matrix column verified for FC1–FC15.

### PY3 — Open-FDD family and differential test

**Depends on:** PY2, C3. **Size:** XL. **Milestone:** M4.

- [ ] Implement `openfdd.*` rules natively against the spec semantics chosen in each card.
- [ ] `tests/differential/test_against_openfdd.py`: install upstream `open-fdd[oracle]` at the pinned
      version in an isolated environment (a separate uv group, never a runtime dependency) and
      compare summaries on the upstream parity dataset and on our vectors.
- [ ] `tests/differential/known_differences.json`: each accepted difference with rule, cause and
      upstream issue link. An unexplained difference fails the test.

Acceptance: 83 rules with upstream pandas twins either match or are listed with a cause; the 6
SQL-only rules are checked against the SQL engine instead (SQL3).

### PY4 — Compatibility interface and legacy migration

- [ ] `open_building_analytics.compat`: `run_analysis(data_df, params, output_col)` and
      `generate_sample_config()` for every rule, generated from the card, so the original working-group
      interface keeps working. Document the mapping to the new API.
- [ ] Migrate or retire legacy rule modules as C8 decides each one.

### PY5 — Remaining families

- [ ] APAR, VPACC (with `core/cusum.py`), AIRCx, G36 single-zone and fan-coil, `oba.*`.

---

## Rust

Workspace in `packages/rust/`. Crates: `oba-rules` (kernels, no I/O), `oba-wasm` (browser binding),
`oba-cli` (run rules on CSV, conformance runner). MSRV 1.85, `#![deny(missing_docs)]`.

### RS0 — Reuse decision and crate layout

**Depends on:** F1, S3. **Size:** S. **Milestone:** M1.

- [ ] Read `../ace-s223-explorer/crates/s223-fdd` (`apar/`, `guideline36/`, about 3,000 lines) and
      decide per the owner (decision 3): port its kernels into `oba-rules` and have the S223 explorer
      depend on the published crate later (recommended), or keep them separate and only share vectors.
- [ ] Record the decision and a comparison of its G36 semantics against `spec/semantics.md` in
      `docs/evidence/s223-fdd-comparison.md`. That crate binds by graph query and returns
      applicable, not applicable or unknown; the three-valued result maps directly to our spec.
- [ ] Data model: rule kernels take slices of `f64` timestamps and `Option<f64>` (or NaN-coded)
      columns, not a dataframe type. Polars is not a dependency of `oba-rules`; its crate has
      frequent breaking releases and no supported browser build. An optional `oba-polars` adapter
      can come later.

Acceptance: decision recorded; crate skeleton builds for native and `wasm32-unknown-unknown`.

### RS1 — Kernel and slice rules

**Depends on:** RS0, S5. **Size:** L. **Milestone:** M1.

- [ ] `oba-rules/src/core/` mirroring the Python stage modules; a `Rule` trait with
      `evaluate(&Inputs, &Params) -> RuleOutput` (batch) and a `State` type with
      `step(sample) -> SampleOutput` (streaming). Batch is defined as a fold of `step`, which gives
      the batch and streaming agreement the spec requires.
- [ ] Slice rules in `oba-rules/src/rules/g36/mzvav/fc01.rs`, `fc04.rs`, and the flatline rule.
- [ ] Card metadata compiled in from generated Rust (`build.rs` reads cards), with a drift check.
- [ ] `oba-cli conformance --rules <glob> --out results.json`.

Acceptance: slice vectors pass at Level 2 in both batch and streaming modes; no `unsafe`; clippy
clean.

### RS2 — WASM binding and worker contract

**Depends on:** RS1. **Size:** M. **Milestone:** M1.

- [ ] `oba-wasm`: `cdylib` and `rlib`, `wasm-bindgen`, functions `list_rules()`,
      `describe(rule_id)`, `run(rule_id, inputs, params)`. Inputs cross as typed arrays (one
      `Float64Array` per role with NaN for missing); outputs as typed arrays plus a small JSON
      summary. Avoid large JSON strings for series.
- [ ] TypeScript types via ts-rs into `web/src/lib/generated/`, with a `--check` drift gate.
- [ ] `web/src/workers/engine.worker.ts` and a typed client; the worker contract is documented in
      `contracts/runtime-api.md`.
- [ ] `wasm-pack` pinned to the version used in the S223 explorer.

Acceptance: the rule page slider re-evaluates a 2,000-sample vector in under 5 ms in the worker;
compressed WASM size recorded.

### RS3 — G36 AHU set

- [ ] FC1–FC15, by port or new code per RS0, verified against vectors.

### RS4 — CLI, streaming API and remaining families

- [ ] `oba-cli run --rule <id> --input data.csv --map mapping.json`.
- [ ] Open-FDD family, APAR, VPACC, AIRCx and the rest; publish `oba-rules` to crates.io at M4.
- [ ] Document the streaming API for edge use (no allocation per step after initialisation).

---

## SQL

`packages/sql/`. One file per rule plus shared fragments. Target: SQL that runs unchanged on DuckDB
and PostgreSQL 14 or later using standard window functions. TimescaleDB features are optional
deployment helpers, never required.

### SQL0 — Dialect, input contract and harness

**Depends on:** F1, S3. **Size:** M. **Milestone:** M1.

- [ ] `packages/sql/README.md`: the input contract (a relation `history(equipment_id,
      timestamp_utc, <role columns>)` in SI), the output contract, and the parameter mechanism.
      Parameters are supplied as a one-row `params` relation joined into the query, not by string
      templating, so rule files are plain SQL that can be read and run as-is.
- [ ] Output forms: every rule provides a **series** query (one row per sample with `raw` and
      `confirmed`) for teaching and Level 2 conformance, and a **summary** query built on it.
- [ ] Shared fragments as views or macros under `packages/sql/lib/`: held seconds and gap flags,
      streak identification (gaps and islands), elapsed-time confirmation, trailing time-window mean.
- [ ] Harness `packages/sql/harness/run.py`: loads a vector into DuckDB in process, runs the rule,
      writes conformance results. A PostgreSQL job runs the same files against a service container
      in CI. The harness is Python but contains no rule logic.
- [ ] `scripts/check_sql_portability.py`: every rule file executes on both engines; a denylist of
      non-portable functions (upstream hit this with `BOOL_OR` on SQLite, issue #1896).

Acceptance: fragments have their own vectors; both engines agree on them.

### SQL1 — Slice rules

- [ ] `rules/g36/mzvav/fc01.sql`, `fc04.sql`, and the flatline rule, each with series and summary
      forms.

Acceptance: slice vectors pass at Level 2 on DuckDB and PostgreSQL.

### SQL2 — G36 AHU set

- [ ] FC1–FC15. Operating state derived in a shared view.

### SQL3 — Open-FDD family alignment

**Depends on:** SQL2, C3. **Size:** L. **Milestone:** M4.
Goal: do not duplicate upstream's production SQL; teach it and stay comparable with it.

- [ ] For each `openfdd.*` rule, our file is a readable teaching form (series and summary) written
      to our contracts. The rule page links upstream's production SQL at the pinned commit.
- [ ] Differential test: run upstream's rendered SQL (via its `render_rule.py`, executed in an
      isolated environment at the pinned version) and ours on the parity dataset in DuckDB; compare
      summaries; list accepted differences with causes.
- [ ] Track upstream issue #1943 (named SQL blocks). If upstream's blocks converge with our
      fragments, propose sharing them.

Acceptance: 89 rules compared; differences explained.

### SQL4 — Remaining families

- [ ] APAR, VPACC (CUSUM as a recursive or windowed form; if neither is portable, mark Level 1 with
      the reason), AIRCx, the rest.
- [ ] Optional: a dbt package layout, only if a user asks for it.
