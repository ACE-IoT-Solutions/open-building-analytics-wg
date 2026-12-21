# Open Building Analytics: roadmap

As of 2026-12-12. This folder is the workplan for turning this repository from a 2023-era interface
straw-man into (1) a public learning portal for building analytics rules and (2) a multi-language
rule library, `open-building-analytics`, verified by one shared conformance suite.

Read this file first, then the workstream file you are picking up.

| File | Workstream | Packages |
|---|---|---|
| [00-foundation.md](00-foundation.md) | Repo restructure, CI, licensing, upstream sync, release | F0–F8 |
| [01-rule-spec-and-conformance.md](01-rule-spec-and-conformance.md) | Rule card, evaluation semantics, golden vectors, conformance matrix | S0–S8 |
| [02-rule-catalog.md](02-rule-catalog.md) | Rule content: G36, Open-FDD, APAR, VPACC, AIRCx and others | C0–C11 |
| [03-learning-portal.md](03-learning-portal.md) | Vue portal: rule pages, lessons, playground, quiz | W0–W11 |
| [04-python-rust-sql.md](04-python-rust-sql.md) | Python, Rust/WASM and SQL implementations | PY, RS, SQL |
| [05-r-axon-cdl.md](05-r-axon-cdl.md) | R, Axon/Fantom and CDL/CXF implementations | R, AX, CDL |
| [06-rule-knowledge-graph.md](06-rule-knowledge-graph.md) | OBA ontology, fault concepts, rule graph, point-based rule selection | KG0–KG12 |
| [rule-inventory.md](rule-inventory.md) | Every rule we intend to cover, by source | reference |

## Context

The README in this repo describes Open-FDD as "a collection of FDD algorithms implemented around the
ASHRAE Guideline 36 fault definitions" and proposes a pandas `run_analysis(df, params, output_col)`
interface. Both statements are out of date.

- Open-FDD 5.1.0 (upstream `bbartling/open-fdd`, commit `16b34032`) ships 89 SQL rules and 83 pandas
  twins, in SI units, with CI that holds DuckDB, PostgreSQL, TimescaleDB and pandas to the same
  verdicts. Inputs are bound by a point-role vocabulary derived from ASHRAE 223 with Haystack bindings.
- Two of our six target languages (Python and SQL) therefore already exist upstream for the Open-FDD
  rule family. Our original contribution is the explanation (text, math, diagrams, worked examples),
  the other languages, the other rule families, and a language-neutral conformance suite.
- The sibling learning sites (`../bacnet-network-calculator`, `../ace-hmi-primer`,
  `../ace-s223-explorer`, `../ace-cdl-explorer`) set the house pattern for the portal.
- `../ace-s223-explorer/crates/s223-fdd` already implements the 28 NIST APAR rules and G36 FC1–FC15 in
  Rust. `../ace-cdl-explorer` publishes `cdl-model`, `cdl-cxf`, `cdl-blocks` and `cdl-exec` (0.2.0),
  which read, write and execute CXF.

## Decisions already made

These are the planning assumptions. Items marked **owner** need a named person to confirm before the
package that depends on them starts; the recommended choice is what the plans assume.

| # | Decision | Basis |
|---|---|---|
| D1 | The portal and the packages live in this repository as a monorepo. `../open-building-analytics-portal` (a 2-commit 2023 Streamlit prototype with broken symlinks) is superseded and archived. | Survey of that repo. **owner** to archive. |
| D2 | The unit of content is the **rule card**: one machine-readable file per rule that drives the rule page, every language's metadata and the conformance vectors. | Prior art: Open-FDD registry, open-control-library fault cards. |
| D3 | SI units are canonical in the spec and in every implementation. The portal displays imperial as a view. | Matches Open-FDD 5.x, G36 SI tables and `s223-fdd`. |
| D4 | Rule inputs are named by role. Revised 2026-12-19: each point role is defined by one Brick class, or an `oawg` extension class authored as a Brick extension, and named from that class; Open-FDD role names become an alias table at the oracle boundary. See [06-rule-knowledge-graph.md](06-rule-knowledge-graph.md) KD4, KG1, KG1R. | Originally the pinned Open-FDD vocabulary; changed so rules can be selected by a site's Brick points and gaps can be contributed back to Brick. |
| D5 | Every rule belongs to exactly one family and has exactly one set of semantics. A G36 fault condition and Open-FDD's version of it are two cards linked as variants, not one card with modes. | Their thresholds, averaging and full-load tests differ (see Facts). |
| D6 | Each language implementation is native and idiomatic, because the code is shown on the rule page as teaching material. No language wraps another's binary as its primary implementation. | The learning goal; also Axon, SQL and CDL cannot wrap a Rust core. |
| D7 | The portal's interactive examples run the Rust implementation compiled to WASM in a Web Worker. | House pattern in the S223 and CDL explorers. |
| D8 | Conformance is decided by shared golden vectors, never by one implementation agreeing with itself. Expected values come from hand derivation, the cited source, or an independent oracle. | Evidence rule from `ace-s223-explorer/docs/plans`. |
| D9 | For the Open-FDD family we do not fork the rules. We pin an upstream version, generate draft cards from its registry, test against its pandas implementation as an oracle, and report differences upstream. | Upstream is MIT and actively changing. |
| D10 | Portal stack: Vue 3, TypeScript, Vite, SCSS, static build, hash routing, GitHub Pages from a `deploy` branch. | Sibling majority; SCSS per the global standard. |
| D11 | Original prose only. No ASHRAE table or clause text is reproduced; licensed PDFs stay local and gitignored. | Sibling content-source policies. |
| D12 | Plans and authored source files stay under 500 lines. | Repo and sibling rule. |

## Knowledge-graph decisions

Confirmed by the owner on 2026-12-20 for [workstream KG](06-rule-knowledge-graph.md).

| Decision | Current choice | Status |
|---|---|---|
| Namespace | `urn:oba:ontology:draft:` during development | Draft URN authorized; public namespace and registration deferred |
| Brick release | Complete Brick 1.5.0, retaining the already pinned release/source hash | Approved |
| Domain review | Andrew Rodgers approves role mappings before KG1R; concept review remains required in KG3 | Role-review gate confirmed; no mappings approved yet |
| Graph renderer | Accessible SVG with equivalent list/table; no renderer dependency | Approved |
| Role naming | snake_case class local name; equipment prefix only to distinguish equipment bindings | Approved |
| Publication and outreach | No public namespace publication or upstream contact in this foundation change | Pending separate owner authorization |

Foundation scope and prior art: [docs/kb](../kb/README.md). The Rust sensor-sweeps candidate
remains postponed; KG's later Rust applicability engine is a separate planned implementation.

## Facts the plans rely on

Measured on 2026-12-12 unless noted.

- Upstream rule count: 89 registry entries, 83 with pandas twins, 6 SQL-only. 15 are G36 AHU fault
  conditions (FC1–FC12, FC13-SAT-HIGH, FC14, FC15). There is no FC16 upstream.
- Upstream publishes LaTeX and a symbol table for every rule in
  `open_fdd/notebook/rule_math_{a,b,c}.py`, and a deterministic synthetic data generator in
  `open_fdd/parity/dataset.py` with pinned verdicts in `tests/parity/baseline.json`.
- Upstream's own audit (`docs/rules/defaults-g36.md`) shows its defaults differ from the G36 published
  SI values. Examples: MAT sensor error 0.639 °C against 3 °C; supply fan rise 0.306 °C against 1 °C;
  full-load test at 90 % against 99 %; operating-state changes 5 per clock hour against 7 in a trailing
  hour. Upstream compares instantaneous samples with a confirm delay; G36 uses averaged values.
- Upstream semantics are still moving: null handling (#1951, #2008), FC4 (#1907) and a refactor of the
  SQL templates into named blocks (#1943) are open.
- This repo holds 17 rules in imperial units with column-name inputs, 62 tests, committed
  `__pycache__` files, and duplicate flat and nested rule modules. Seven root-level markdown files are
  untracked. The README's "production-ready" label and dollar-impact figures have no cited source.
- `jscott3201/open-control-library` (Apache-2.0, early access) publishes 137 fault rules as CDL block
  graphs in CXF with test vectors. It is the closest prior art for the CDL track.
- Haxall 4.0.7 has no open rule engine; rules ship as Axon functions in a Xeto lib. Coldxall
  (`ACE-IoT-Solutions/coldxall`) is our own private Rust Haystack runtime with an Axon implementation.
- ASHRAE 231-2026 (CDL) and 223-2026 are published and paywalled. The free CDL/CXF specification is
  at obc.lbl.gov/specification.

Not verified, and assigned to package C0: G36 section numbers and the per-fault operating-state
table (we hold no copy of the guideline; sources so far are upstream's audit and public addenda), the
RP-1043 fault list, and the ASHRAE 90.1 economizer FDD wording.

## Target repository layout

```
spec/                 rule-card schema, semantics, roles, units, vector format
rules/<family>/<id>/  card.yaml, vectors/, figures/, notes
packages/python/      open-building-analytics (PyPI)
packages/rust/        crates: oba-rules, oba-wasm, oba-cli
packages/sql/         portable SQL rules and DuckDB/PostgreSQL harness
packages/r/           R package
packages/axon/        Xeto lib with Axon functions; Fantom pod
packages/cdl/         CXF and Modelica artifacts, generator, verifier
conformance/          runner contract, report schema, matrix builder
web/                  Vue portal
docs/                 plans, source policy, evidence
```

## Milestones

| Milestone | Outcome | Acceptance |
|---|---|---|
| M0 Foundation | Clean monorepo, CI green, source policy, spec draft v0, decisions confirmed | F0–F3, S0–S3, C0 done |
| M1 Vertical slice | Three rules (G36 FC1, G36 FC4, a sensor flatline rule) exist end to end: card, vectors, Python, Rust/WASM, SQL, and a live rule page with an interactive example | The three pages are deployed; the conformance matrix shows three languages green on those rules |
| M2 G36 AHU complete | All 15 multi-zone fault conditions described, diagrammed and implemented in Python, Rust and SQL; portal announced publicly | Every FC page meets the rule-page definition of done in 02 |
| M3 All six languages | R, Axon and CDL/CXF reach the G36 AHU set (CDL where expressible) | Matrix shows six columns for FC1–FC15 with every gap explained |
| M4 Open-FDD catalog | All 89 upstream rules have cards and pages; implemented in at least Python, Rust and SQL | Differential test against pinned upstream passes or lists each difference |
| M5 Wider catalog | APAR (28), VPACC (3), PNNL AIRCx (17), G36 single-zone and fan-coil conditions, reconciled legacy rules | Counts in rule-inventory.md are met |
| M6 Release 1.0 | Packages published, spec 1.0 frozen, quiz and lessons complete | F7 release checklist passes |

M1 is the gate for everything else. Do not start breadth work (M2 and later) until the slice has
exercised the card, the vectors and the conformance runner in three languages and the spec has been
revised from what was learned.

## Dependency graph

```
F0 ─ F1 ─ F2 ─────────────────────────────────────────────── F7
        └ S0 ─ S1 ─ S2 ─ S3 ─ S4 ─ S5 ─ S6 ─ S7 ─ S8
C0 ─ C1 ─────────── C2 ─── C3 ─ C4..C9
                    │
       PY0 RS0 SQL0 ┴ (slice) ─ PY1.. RS1.. SQL1..  ─ R0.. AX0.. CDL0..
W0 ─ W1 ─ W2 ─ W3 (slice page) ─ W4..W11
```

## Rules that apply to every package

1. The gate stays green: lint, type check, unit tests and conformance for every language touched.
2. A rule implementation is merged only with its card and at least the minimum vector set (S5).
3. A claim about a standard is accepted only with a public, pinned source as the witness. Tests
   written alongside the code show regression safety, not conformance to the source.
4. One feature branch and one squash-merged PR per package or per rule batch.
5. Move-only PRs and behaviour-changing PRs are separate.
6. No file over 500 lines. No loose markdown in the repo root.
7. State limits openly on the page: these are educational reference implementations and screening
   rules, not commissioned controls and not a compliance claim.

## Risks

| Risk | Mitigation |
|---|---|
| The spec is designed in the abstract and does not fit stateful rules | M1 slice deliberately includes FC4 (state counting) and a windowed sensor rule |
| Upstream changes faster than we can track | Pin a version; `scripts/sync_openfdd.py` produces a drift report (F5); cards generated, prose hand-written |
| Six languages times roughly 150 rules is too much hand work | Breadth is staged by milestone; the matrix makes gaps visible instead of blocking release |
| Copyright in ASHRAE text | D11, package C0, review checklist item on every rule page |
| Unsourced claims carried over from the existing repo documents | C8 and C10 require a citation or removal |
| CDL cannot express batch statistics | Each card records CDL expressibility; unsupported rules are listed with the reason |
| Haxall has no test runner or official image | AX0 builds a scripted `axonsh` harness and a pinned container first |
| Duplicating open-control-library or `s223-fdd` | CDL0 and RS0 start with a reuse decision; cross-reference map in C9 |

## Open decisions for the owner

1. Confirm D1: archive `open-building-analytics-portal`, and whether this repo keeps the name
   `open-building-analytics-wg`.
2. Package names and namespaces: PyPI `open-building-analytics`, crates `oba-rules`, R package name,
   Xeto lib name. F6 checks availability.
3. Whether `oba-rules` becomes the home of the APAR and G36 kernels now in `s223-fdd`, with the S223
   explorer later depending on it (recommended), or the two stay separate.
4. Whether Coldxall may be named and linked on the public portal while its repo is private.
5. Working-group governance: who reviews rule content, and how outside contributors propose rules.
6. Whether to approach the Open-FDD and open-control-library maintainers before M2 about shared
   vectors and cross-linking (recommended).
7. Analytics and the quiz results receiver: adopt the sibling Google Apps Script receiver or omit.
8. Acquire a licensed copy of Guideline 36-2024 for reviewers, kept out of the repo.
