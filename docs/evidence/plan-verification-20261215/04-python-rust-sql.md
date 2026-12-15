# Verification ledger: python rust sql

Audit base: `0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385`, 2026-12-15. [Scope and priorities](README.md).
Original requirements: [04-python-rust-sql.md](../../plans/04-python-rust-sql.md). Original checkboxes are unchanged.

Package states apply only to the explicit scope below. A verified native slice does not complete later families.

| Package | State | Concrete evidence | Scope / remaining work |
|---|---|---|---|
| PY0 | verified | [Evidence](../pr3-clean-checkout-and-package.md) | Native core/card API and outside-checkout installed package accepted for recorded corpus. |
| PY1 | verified | [Evidence](../m1-live-acceptance.md) | Three slice native Level 2 implementations and runner accepted. |
| PY2 | verified | [Evidence](../fc13-fc15-native.md) | All 15 AHU native kernels and operating-state utility pass independent canonical cases. |
| PY3 | partial | [Evidence](../source-screening-native-admission/pr42-composition/README.md) | 21 native Open-FDD screens; remaining 68,83-twin pandas differential and six SQL-only handling pending. |
| PY4 | partial | [Evidence](../legacy-c8-reconciliation/review.md) | Historical aliases exist; card-generated compat API and17 migrations/retirements remain. Legacy is nonempty. |
| PY5 | partial | [Evidence](../apar-native-admission/composition81/README.md) | 28 APAR native kernels admitted; VPACC/AIRCx/unitary/original SI rules remain absent at base. |
| RS0 | verified | [Evidence](../s223-fdd-comparison.md) | Reuse comparison, approved future home and native/WASM layout accepted. Future sibling dependency migration is separate. |
| RS1 | verified | [Evidence](../rust-runtime-audit.md) | Native stages/slice batch-streaming fold, card embedding and runner accepted. |
| RS2 | verified | [Evidence](../ui-slider-latency.md) | Pinned WASM and typed worker, public 2000-sample/frame acceptance exist for recorded cohorts. |
| RS3 | verified | [Evidence](../fc13-fc15-native.md) | All 15 canonical AHU Rust kernels accepted on independent vectors. |
| RS4 | partial | [Evidence](../rust-package-current-admission/README.md) | CLI, extracted core/CLI installability and streaming evidence exist; complete remaining families, no-per-step-allocation proof as required and crates.io publication. Dry run is not published. |
| SQL0 | verified | [Evidence](../sql-slice.md) | Native fragments/input contract and real DuckDB/PostgreSQL harness/portability checks accepted. |
| SQL1 | verified | [Evidence](../m1-live-acceptance.md) | Three slice queries pass Level 2 on both engines. |
| SQL2 | verified | [Evidence](../fc13-fc15-native.md) | 15 AHU native queries and operating-state view accepted. |
| SQL3 | partial | [Evidence](../openfdd-postgres-native/README.md) | 15 Source profiles use pinned PostgreSQL execution; DuckDB Source cells remain unavailable. Complete 89 teaching queries/oracle differences and honest per-engine support. |
| SQL4 | pending | [Evidence](../../../packages/sql/README.md) | Native APAR/VPACC/AIRCx/unitary families absent. Portable recursive/windowed CUSUM or explicitly justified Level 1 exception needed. Optional dbt has no user request. |

## Individual feature ledger

Feature IDs count the original plan checkboxes in source order within each package. Read each alongside its package evidence and remaining scope. `partial` means the feature has unfinished scope; it does not assert that all its artifacts are absent. `verified` remains limited to the recorded corpus/revision and explicit acceptance, never future breadth.

| Feature | State | Original requirement |
|---|---|---|
| PY0.1 | verified | `src/open_building_analytics/core/`: `timebase.py` (held intervals, gaps), `gates.py`, `confirm.py`, `smoothing.py`, `result.py` (`RuleResult` with series and summary), `status.py`. |
| PY0.2 | verified | `src/open_building_analytics/cards.py`: pydantic models for the card, loaded from packaged card data (cards are copied into the wheel at build time by a hatch build hook). |
| PY0.3 | verified | Public API: `run(rule_id, frame, params=None) -> RuleResult`, `list_rules()`, `describe(rule_id)`. Input frame is indexed by UTC timestamp with role-named columns. |
| PY0.4 | verified | Unit tests for each pipeline stage against the numeric examples in `spec/semantics.md`. |
| PY1.1 | verified | `rules/g36/mzvav/fc01.py`, `fc04.py`, and the sensor flatline rule. |
| PY1.2 | verified | `python -m open_building_analytics.conformance --rules <glob> --out results.json`. |
| PY1.3 | verified | pytest parametrised over vectors so failures name the rule and case. |
| PY2.1 | verified | FC1–FC15 with averaged inputs, operating-state determination in `core/operating_state.py`, and tests for the state logic on its own. |
| PY3.1 | partial | Implement `openfdd.*` rules natively against the spec semantics chosen in each card. |
| PY3.2 | partial | `tests/differential/test_against_openfdd.py`: install upstream `open-fdd[oracle]` at the pinned version in an isolated environment (a separate uv group, never a runtime dependency) and compare summaries on the upstream parity dataset and on our vectors. |
| PY3.3 | partial | `tests/differential/known_differences.json`: each accepted difference with rule, cause and upstream issue link. An unexplained difference fails the test. |
| PY4.1 | partial | `open_building_analytics.compat`: `run_analysis(data_df, params, output_col)` and `generate_sample_config()` for every rule, generated from the card, so the original working-group interface keeps working. Document the mapping to the new API. |
| PY4.2 | partial | Migrate or retire legacy rule modules as C8 decides each one. |
| PY5.1 | partial | APAR, VPACC (with `core/cusum.py`), AIRCx, G36 single-zone and fan-coil, `oba.*`. |
| RS0.1 | verified | Read `../ace-s223-explorer/crates/s223-fdd` (`apar/`, `guideline36/`, about 3,000 lines) and decide per the owner (decision 3): port its kernels into `oba-rules` and have the S223 explorer depend on the published crate later (recommended), or keep them separate and only share vectors. |
| RS0.2 | verified | Record the decision and a comparison of its G36 semantics against `spec/semantics.md` in `docs/evidence/s223-fdd-comparison.md`. That crate binds by graph query and returns applicable, not applicable or unknown; the three-valued result maps directly to our spec. |
| RS0.3 | verified | Data model: rule kernels take slices of `f64` timestamps and `Option<f64>` (or NaN-coded) columns, not a dataframe type. Polars is not a dependency of `oba-rules`; its crate has frequent breaking releases and no supported browser build. An optional `oba-polars` adapter can come later. |
| RS1.1 | verified | `oba-rules/src/core/` mirroring the Python stage modules; a `Rule` trait with `evaluate(&Inputs, &Params) -> RuleOutput` (batch) and a `State` type with `step(sample) -> SampleOutput` (streaming). Batch is defined as a fold of `step`, which gives the batch and streaming agreement the spec requires. |
| RS1.2 | verified | Slice rules in `oba-rules/src/rules/g36/mzvav/fc01.rs`, `fc04.rs`, and the flatline rule. |
| RS1.3 | verified | Card metadata compiled in from generated Rust (`build.rs` reads cards), with a drift check. |
| RS1.4 | verified | `oba-cli conformance --rules <glob> --out results.json`. |
| RS2.1 | verified | `oba-wasm`: `cdylib` and `rlib`, `wasm-bindgen`, functions `list_rules()`, `describe(rule_id)`, `run(rule_id, inputs, params)`. Inputs cross as typed arrays (one `Float64Array` per role with NaN for missing); outputs as typed arrays plus a small JSON summary. Avoid large JSON strings for series. |
| RS2.2 | verified | TypeScript types via ts-rs into `web/src/lib/generated/`, with a `--check` drift gate. |
| RS2.3 | verified | `web/src/workers/engine.worker.ts` and a typed client; the worker contract is documented in `contracts/runtime-api.md`. |
| RS2.4 | verified | `wasm-pack` pinned to the version used in the S223 explorer. |
| RS3.1 | verified | FC1–FC15, by port or new code per RS0, verified against vectors. |
| RS4.1 | partial | `oba-cli run --rule <id> --input data.csv --map mapping.json`. |
| RS4.2 | partial | Open-FDD family, APAR, VPACC, AIRCx and the rest; publish `oba-rules` to crates.io at M4. |
| RS4.3 | partial | Document the streaming API for edge use (no allocation per step after initialisation). |
| SQL0.1 | verified | `packages/sql/README.md`: the input contract (a relation `history(equipment_id, timestamp_utc, <role columns>)` in SI), the output contract, and the parameter mechanism. Parameters are supplied as a one-row `params` relation joined into the query, not by string templating, so rule files are plain SQL that can be read and run as-is. |
| SQL0.2 | verified | Output forms: every rule provides a **series** query (one row per sample with `raw` and `confirmed`) for teaching and Level 2 conformance, and a **summary** query built on it. |
| SQL0.3 | verified | Shared fragments as views or macros under `packages/sql/lib/`: held seconds and gap flags, streak identification (gaps and islands), elapsed-time confirmation, trailing time-window mean. |
| SQL0.4 | verified | Harness `packages/sql/harness/run.py`: loads a vector into DuckDB in process, runs the rule, writes conformance results. A PostgreSQL job runs the same files against a service container in CI. The harness is Python but contains no rule logic. |
| SQL0.5 | verified | `scripts/check_sql_portability.py`: every rule file executes on both engines; a denylist of non-portable functions (upstream hit this with `BOOL_OR` on SQLite, issue #1896). |
| SQL1.1 | verified | `rules/g36/mzvav/fc01.sql`, `fc04.sql`, and the flatline rule, each with series and summary forms. |
| SQL2.1 | verified | FC1–FC15. Operating state derived in a shared view. |
| SQL3.1 | partial | For each `openfdd.*` rule, our file is a readable teaching form (series and summary) written to our contracts. The rule page links upstream's production SQL at the pinned commit. |
| SQL3.2 | partial | Differential test: run upstream's rendered SQL (via its `render_rule.py`, executed in an isolated environment at the pinned version) and ours on the parity dataset in DuckDB; compare summaries; list accepted differences with causes. |
| SQL3.3 | partial | Track upstream issue #1943 (named SQL blocks). If upstream's blocks converge with our fragments, propose sharing them. |
| SQL4.1 | pending | APAR, VPACC (CUSUM as a recursive or windowed form; if neither is portable, mark Level 1 with the reason), AIRCx, the rest. |
| SQL4.2 | deferred | Optional: a dbt package layout, only if a user asks for it. |

No numerical tests, native runners, remote workflows or publication were executed by this documentation audit. Existing receipts remain attributed to their actual authors/revisions.
