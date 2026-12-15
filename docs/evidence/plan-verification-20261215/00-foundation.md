# Verification ledger: foundation

Audit base: `0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385`, 2026-12-15. [Scope and priorities](README.md).
Original requirements: [00-foundation.md](../../plans/00-foundation.md). Original checkboxes are unchanged.

Package states apply only to the explicit scope below. A verified native slice does not complete later families.

| Package | State | Concrete evidence | Scope / remaining work |
|---|---|---|---|
| F0 | verified | [Evidence](../foundation-baseline.md) | Baseline, byte custody and compatibility differences recorded; flat variants intentionally preserved, not deleted as equivalent. |
| F1 | verified | [Evidence](../pr3-clean-checkout-and-package.md) | Move-only history and clean installed Python package evidenced for their recorded revisions. |
| F2 | partial | [Evidence](../../../.github/workflows/ci.yml) | Current language/path/nightly workflows exist; retain actual failure-injection acceptance for every language and missing-vector card, plus scheduled execution evidence. |
| F3 | verified | [Evidence](../licensing-audit.md) | Current-source/import licensing and existing package notices accepted; audit new imports/release archives separately. |
| F4 | verified | [Evidence](../f4-contributor-walkthrough.md) | Instructions and isolated Python contributor walkthrough accepted; other-language walkthroughs are separate coverage. |
| F5 | partial | [Evidence](../openfdd-sync-verification.md) | 89 draft generation and drift tooling evidenced; complete behavioral changelog/parity correspondence and actual monthly-run receipt. Outreach held. |
| F6 | partial | [Evidence](../../package-identity.md) | Approved names and policy exist; actual registry/r-universe/Xeto reservations remain absent. Lookups are not reservations. |
| F7 | pending | [Evidence](../rust-package-current-admission/merged-dry-run/README.md) | Core Cargo publish dry run succeeded; CLI requires core publication first. Add tag workflows, per-package changelogs, release checklist, exact reports, all archives and installed release proofs; no release is published. |
| F8 | verified | [Evidence](../../governance.md) | ACE coordination, ordinary maintainer review, issue forms and upstream relationship documented. External outreach remains owner-held. |

## Individual feature ledger

Feature IDs count the original plan checkboxes in source order within each package. Read each alongside its package evidence and remaining scope. `partial` means the feature has unfinished scope; it does not assert that all its artifacts are absent. `verified` remains limited to the recorded corpus/revision and explicit acceptance, never future breadth.

| Feature | State | Original requirement |
|---|---|---|
| F0.1 | verified | Decide the fate of `air-and-water`: open a PR to `main` and squash-merge it as the legacy baseline, so later moves have history to point at. |
| F0.2 | verified | Add `.gitignore` (Python, Node, Rust `target/`, R, `.venv`, `.DS_Store`, `.claude-flow/`, `.hive-mind/`, `sources-licensed/`). |
| F0.3 | verified | Remove tracked `__pycache__` directories with `git rm -r --cached`. |
| F0.4 | verified | Delete the four flat duplicates (`rules/ahu_leaking_cooling_valve.py`, `rules/ahu_sensor_bias.py`, `rules/ahu_stuck_oa_damper.py`, `rules/vav_leaking_reheat_valve.py`) after confirming the nested modules cover them; record any behavioural difference in the PR. |
| F0.5 | verified | Merge the two test trees into one; delete `src/open_building_analytics_wg/tests/`. |
| F0.6 | verified | Move the five untracked root markdown documents to `docs/legacy/` unchanged and commit them, with a header line on each: "Unreviewed draft. Figures and claims are not yet sourced. See docs/plans/02-rule-catalog.md C8 and C10." |
| F0.7 | verified | Run the existing 62 tests and record the result in the PR. |
| F1.1 | verified | Create `spec/`, `rules/`, `packages/{python,rust,sql,r,axon,cdl}/`, `conformance/`, `web/`, each with a short README stating its purpose and owner workstream. |
| F1.2 | verified | Move `src/open_building_analytics_wg/` to `packages/python/src/open_building_analytics/legacy/` and `tests/` to `packages/python/tests/legacy/`, as a move-only PR. Keep imports working. |
| F1.3 | verified | Root `pyproject.toml` becomes a uv workspace; `packages/python/pyproject.toml` owns the package. Python 3.13 in `.python-version`. |
| F1.4 | verified | Root `Cargo.toml` workspace pointing at `packages/rust/crates/*`, edition 2021, MSRV 1.85 to match `../ace-s223-explorer`. |
| F1.5 | verified | Root `justfile` (or `Makefile`) with one entry point per gate: `lint`, `test`, `conformance`, `web`, each delegating to the language tool. |
| F1.6 | verified | Rewrite the root README: what the project is now, link to the portal, the six packages, how to contribute a rule. Move the interface straw-man text to `docs/legacy/interface-v0.md`. |
| F2.1 | verified | `.pre-commit-config.yaml`: ruff (lint and format, `--fix --exit-non-zero-on-fix`), pyrefly (blocking), trailing-whitespace, end-of-file-fixer, check-yaml, check-toml. |
| F2.2 | verified | `[tool.ruff]` line length 100; `[tool.pyrefly]` configuration. |
| F2.3 | partial | `.github/workflows/ci.yml` on pull requests with path-filtered jobs: `python`, `rust` (fmt, clippy with warnings denied, test, `wasm32-unknown-unknown` build), `sql`, `r`, `axon`, `cdl`, `web` (type check, unit tests, build), `cards` (schema validation of every card), `conformance` (S7). |
| F2.4 | verified | `scripts/check_file_length.py` enforcing the 500-line limit on authored files, with an allowlist for generated files and vectors. |
| F2.5 | verified | `scripts/check_links.py` for relative links in `docs/`, `spec/` and `rules/`. |
| F2.6 | partial | `.github/workflows/deploy.yml` on push to `deploy`: full gate, build the portal, publish to GitHub Pages (W0 owns the build step). |
| F3.1 | verified | Add `LICENSE` (recommend MIT for code, matching Open-FDD and the sibling explorers) and state the licence for prose and figures (recommend CC BY 4.0). **Owner** confirms. |
| F3.2 | verified | `THIRD_PARTY_NOTICES.md` in `docs/` and a `licenses/` folder: Open-FDD (MIT), LBNL FDD datasets (CC BY 4.0, DOI 10.25984/1881324), VOLTTRON applications (Apache-2.0 and BSD-3), Modelica Buildings Library and `cdl-*` crates, open-control-library (Apache-2.0) if any card or vector derives from it. |
| F3.3 | verified | Record per-source licence and permitted use in `docs/content-source-policy.md` (C0). |
| F3.4 | verified | Do not import GPL code. The SkySpark APAR Axon repository (`mattgwwalker/...`, GPL-3.0) may be read as a reference for results only; no code is copied into `packages/axon/`. |
| F4.1 | verified | Replace the untracked `CLAUDE.md` (which describes the old stub) with an `AGENTS.md` and an identical `CLAUDE.md`, following `../bacnet-network-calculator/AGENTS.md`: toolchain table, layout tree, daily commands, conventions, the rules from the roadmap. |
| F4.2 | verified | `docs/contributing-a-rule.md`: the path from idea to merged rule (card, sources, vectors, implementations, page review). Written after the M1 slice so it reflects what worked. |
| F4.3 | verified | PR template with the rule-page definition of done from 02 as a checklist. |
| F5.1 | verified | `spec/upstream/openfdd.lock.json`: repository URL, commit, release tag, date, and sha256 of `sql/fdd/registry.yaml`, `roles/openfdd-roles.json`, `open_fdd/notebook/rule_math_{a,b,c}.py`, `tests/parity/baseline.json`. Initial pin: `16b34032`, release 5.1.0, PyPI 4.6.0. |
| F5.2 | verified | `scripts/sync_openfdd.py`: clone the pinned commit into a temporary directory (no code from it is executed), read the registry, roles and math tables, and emit `rules/openfdd/_generated/` draft data used by C3. A `--check` mode fails when generated data is stale. |
| F5.3 | partial | `scripts/sync_openfdd.py --diff <new-commit>`: report added, removed and changed rules, parameters, defaults and roles as `docs/evidence/openfdd-drift-<date>.md`. |
| F5.4 | partial | Scheduled workflow (monthly) that runs the diff against upstream `master` and opens an issue. |
| F5.5 | partial | `docs/upstream-findings.md`: differences and errors we find, each with a link to the upstream issue we filed. |
| F6.1 | partial | Check availability and reserve: PyPI `open-building-analytics`; crates.io `oba-rules`, `oba-wasm`, `oba-cli`; r-universe organisation and R package name (R names allow letters, digits and dots only; recommend `openbuildinganalytics`); Xeto lib name (recommend `aceiot.oba`); npm scope if the WASM package is published. |
| F6.2 | verified | One version policy: spec version (`spec/VERSION`) is independent; each package has its own semantic version and declares the spec version it implements. |
| F6.3 | verified | Record the outcome in `docs/package-identity.md`. |
| F7.1 | pending | Tag-driven release workflows: PyPI via trusted publishing (`uv build`, `uv publish`); crates.io; r-universe registration (CRAN submission is a later, separate decision); a Xeto lib zip and Fantom pod attached to the GitHub release; SQL and CDL artifacts as release archives. |
| F7.2 | pending | Each release attaches `conformance.json` for that version. |
| F7.3 | pending | `CHANGELOG.md` per package under `packages/<lang>/`, plus `spec/CHANGELOG.md`. |
| F7.4 | pending | Release checklist in `docs/release-checklist.md`: gates green, matrix regenerated, upstream lock noted, notices current, portal deployed from the same commit. |
| F8.1 | verified | `docs/governance.md`: who may approve rule content, the review states a rule passes through (`draft`, `reviewed`, `verified`; defined in S8), and how disagreements about a rule's definition are recorded (as variants, per D5, not by overwriting). |
| F8.2 | verified | Issue templates: propose a rule, report an error in a rule, report a conformance difference. |
| F8.3 | verified | Decide and document the relationship to Open-FDD and open-control-library (cross-links, shared vectors, where to file issues). |

No numerical tests, native runners, remote workflows or publication were executed by this documentation audit. Existing receipts remain attributed to their actual authors/revisions.
