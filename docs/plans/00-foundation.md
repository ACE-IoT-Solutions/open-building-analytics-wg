# 00 — Foundation: repository, CI, licensing, upstream sync, release

Workstream F. Makes the repository fit to hold six language packages, a portal and a rule catalog.
Roadmap and decisions: [README.md](README.md).

| # | Package | Depends on | Size | Milestone |
|---|---|---|---|---|
| F0 | Baseline and cleanup | none | S | M0 |
| F1 | Monorepo restructure | F0 | M | M0 |
| F2 | CI gates | F1 | M | M0 |
| F3 | Licensing, attribution and notices | F0 | S | M0 |
| F4 | Agent and contributor instructions | F1 | S | M0 |
| F5 | Upstream sync tooling | F1, S1 | M | M1 |
| F6 | Package identity | F1 | S | M1 |
| F7 | Release engineering | all language packages | M | M6 |
| F8 | Working-group governance | F4 | S | M2 |

## Current state

- Branch `air-and-water` is 83 files ahead of `main`. `main` holds only the README and a stub.
- Tracked: `src/open_building_analytics_wg/` (models, fault hierarchy, rollup, 17 rules, plus four
  older flat rule modules that duplicate nested ones), two test trees (`tests/` and
  `src/open_building_analytics_wg/tests/`), and compiled `__pycache__/*.pyc` files.
- Untracked in the repo root: `Air-Side HVAC Fault Detection Report.md`,
  `Water-Side HVAC Fault Detection Report.md`, `FAULT_ROLLUP_GUIDE.md`,
  `WATER_AIR_FAULT_INTERCONNECTIONS.md`, `TEST_REPORT.md`, `CLAUDE.md`, and the tool state folders
  `.claude-flow/` and `.hive-mind/`.
- No `.gitignore`, no CI, no pre-commit configuration, no LICENSE file.
- `pyproject.toml` has hatchling, ruff, pyrefly and pytest but no ruff or pyrefly configuration.

## F0 — Baseline and cleanup

**Depends on:** none. **Size:** S. **Milestone:** M0.
Goal: a clean, reviewable starting point with nothing lost.

- [ ] Decide the fate of `air-and-water`: open a PR to `main` and squash-merge it as the legacy
      baseline, so later moves have history to point at.
- [ ] Add `.gitignore` (Python, Node, Rust `target/`, R, `.venv`, `.DS_Store`, `.claude-flow/`,
      `.hive-mind/`, `sources-licensed/`).
- [ ] Remove tracked `__pycache__` directories with `git rm -r --cached`.
- [ ] Delete the four flat duplicates (`rules/ahu_leaking_cooling_valve.py`, `rules/ahu_sensor_bias.py`,
      `rules/ahu_stuck_oa_damper.py`, `rules/vav_leaking_reheat_valve.py`) after confirming the nested
      modules cover them; record any behavioural difference in the PR.
- [ ] Merge the two test trees into one; delete `src/open_building_analytics_wg/tests/`.
- [ ] Move the five untracked root markdown documents to `docs/legacy/` unchanged and commit them, with
      a header line on each: "Unreviewed draft. Figures and claims are not yet sourced. See
      docs/plans/02-rule-catalog.md C8 and C10."
- [ ] Run the existing 62 tests and record the result in the PR.

Acceptance: `git status` is clean on a fresh clone after `uv sync && uv run pytest`; no compiled or
tool-state files are tracked; the repo root contains no markdown other than README.md, AGENTS.md and
CLAUDE.md. Risks: the flat and nested modules may differ; compare before deleting.

## F1 — Monorepo restructure

**Depends on:** F0. **Size:** M. **Milestone:** M0.
Goal: the target layout in the roadmap exists and the legacy Python code runs from its new home.

- [ ] Create `spec/`, `rules/`, `packages/{python,rust,sql,r,axon,cdl}/`, `conformance/`, `web/`,
      each with a short README stating its purpose and owner workstream.
- [ ] Move `src/open_building_analytics_wg/` to `packages/python/src/open_building_analytics/legacy/`
      and `tests/` to `packages/python/tests/legacy/`, as a move-only PR. Keep imports working.
- [ ] Root `pyproject.toml` becomes a uv workspace; `packages/python/pyproject.toml` owns the package.
      Python 3.13 in `.python-version`.
- [ ] Root `Cargo.toml` workspace pointing at `packages/rust/crates/*`, edition 2021, MSRV 1.85 to
      match `../ace-s223-explorer`.
- [ ] Root `justfile` (or `Makefile`) with one entry point per gate: `lint`, `test`, `conformance`,
      `web`, each delegating to the language tool.
- [ ] Rewrite the root README: what the project is now, link to the portal, the six packages, how to
      contribute a rule. Move the interface straw-man text to `docs/legacy/interface-v0.md`.

Acceptance: legacy tests pass from the new location; `just lint test` succeeds on a clean machine
using only `uv`, `cargo` and `npm`. Risks: none significant; keep the move-only PR free of edits.

## F2 — CI gates

**Depends on:** F1. **Size:** M. **Milestone:** M0, extended as each language lands.
Goal: every PR is checked for every language it touches.

- [ ] `.pre-commit-config.yaml`: ruff (lint and format, `--fix --exit-non-zero-on-fix`), pyrefly
      (blocking), trailing-whitespace, end-of-file-fixer, check-yaml, check-toml.
- [ ] `[tool.ruff]` line length 100; `[tool.pyrefly]` configuration.
- [ ] `.github/workflows/ci.yml` on pull requests with path-filtered jobs: `python`, `rust`
      (fmt, clippy with warnings denied, test, `wasm32-unknown-unknown` build), `sql`, `r`, `axon`,
      `cdl`, `web` (type check, unit tests, build), `cards` (schema validation of every card),
      `conformance` (S7).
- [ ] `scripts/check_file_length.py` enforcing the 500-line limit on authored files, with an
      allowlist for generated files and vectors.
- [ ] `scripts/check_links.py` for relative links in `docs/`, `spec/` and `rules/`.
- [ ] `.github/workflows/deploy.yml` on push to `deploy`: full gate, build the portal, publish to
      GitHub Pages (W0 owns the build step).

Acceptance: a PR that breaks any one language fails only that job and the conformance job; a PR
adding a card without vectors fails `cards`. Risks: CI time; cache `uv`, cargo, npm and the Haxall
image.

## F3 — Licensing, attribution and notices

**Depends on:** F0. **Size:** S. **Milestone:** M0.
Goal: every reused source is permitted and credited.

- [ ] Add `LICENSE` (recommend MIT for code, matching Open-FDD and the sibling explorers) and state
      the licence for prose and figures (recommend CC BY 4.0). **Owner** confirms.
- [ ] `THIRD_PARTY_NOTICES.md` in `docs/` and a `licenses/` folder: Open-FDD (MIT), LBNL FDD datasets
      (CC BY 4.0, DOI 10.25984/1881324), VOLTTRON applications (Apache-2.0 and BSD-3), Modelica
      Buildings Library and `cdl-*` crates, open-control-library (Apache-2.0) if any card or vector
      derives from it.
- [ ] Record per-source licence and permitted use in `docs/content-source-policy.md` (C0).
- [ ] Do not import GPL code. The SkySpark APAR Axon repository (`mattgwwalker/...`, GPL-3.0) may be
      read as a reference for results only; no code is copied into `packages/axon/`.

Acceptance: every file under `rules/` and `packages/` that derives from a third party names its
source and licence in the card or a header. Risks: licence statements here are engineering
guidance; the owner decides whether legal review is needed.

## F4 — Agent and contributor instructions

**Depends on:** F1. **Size:** S. **Milestone:** M0.

- [ ] Replace the untracked `CLAUDE.md` (which describes the old stub) with an `AGENTS.md` and an
      identical `CLAUDE.md`, following `../bacnet-network-calculator/AGENTS.md`: toolchain table,
      layout tree, daily commands, conventions, the rules from the roadmap.
- [ ] `docs/contributing-a-rule.md`: the path from idea to merged rule (card, sources, vectors,
      implementations, page review). Written after the M1 slice so it reflects what worked.
- [ ] PR template with the rule-page definition of done from 02 as a checklist.

Acceptance: a new contributor can add a rule in one language using only these documents.

## F5 — Upstream sync tooling

**Depends on:** F1, S1. **Size:** M. **Milestone:** M1.
Goal: we always know exactly which Open-FDD version our cards and oracle correspond to, and what
changed since.

- [ ] `spec/upstream/openfdd.lock.json`: repository URL, commit, release tag, date, and sha256 of
      `sql/fdd/registry.yaml`, `roles/openfdd-roles.json`, `open_fdd/notebook/rule_math_{a,b,c}.py`,
      `tests/parity/baseline.json`. Initial pin: `16b34032`, release 5.1.0, PyPI 4.6.0.
- [ ] `scripts/sync_openfdd.py`: clone the pinned commit into a temporary directory (no code from it
      is executed), read the registry, roles and math tables, and emit `rules/openfdd/_generated/`
      draft data used by C3. A `--check` mode fails when generated data is stale.
- [ ] `scripts/sync_openfdd.py --diff <new-commit>`: report added, removed and changed rules,
      parameters, defaults and roles as `docs/evidence/openfdd-drift-<date>.md`.
- [ ] Scheduled workflow (monthly) that runs the diff against upstream `master` and opens an issue.
- [ ] `docs/upstream-findings.md`: differences and errors we find, each with a link to the upstream
      issue we filed.

Acceptance: bumping the lock file and re-running the script reproduces `_generated/` byte for byte;
the drift report for 5.0.23 to 5.1.0 lists the changes upstream's changelog lists. Risks: issue
#1943 will restructure the SQL files; the script must depend only on the registry, roles and math
tables, not on SQL text.

## F6 — Package identity

**Depends on:** F1. **Size:** S. **Milestone:** M1.

- [ ] Check availability and reserve: PyPI `open-building-analytics`; crates.io `oba-rules`,
      `oba-wasm`, `oba-cli`; r-universe organisation and R package name (R names allow letters,
      digits and dots only; recommend `openbuildinganalytics`); Xeto lib name (recommend
      `aceiot.oba`); npm scope if the WASM package is published.
- [ ] One version policy: spec version (`spec/VERSION`) is independent; each package has its own
      semantic version and declares the spec version it implements.
- [ ] Record the outcome in `docs/package-identity.md`.

Acceptance: names are reserved or alternatives chosen before any package is published.

## F7 — Release engineering

**Depends on:** all language packages. **Size:** M. **Milestone:** M6, with pre-releases from M2.

- [ ] Tag-driven release workflows: PyPI via trusted publishing (`uv build`, `uv publish`);
      crates.io; r-universe registration (CRAN submission is a later, separate decision); a Xeto lib
      zip and Fantom pod attached to the GitHub release; SQL and CDL artifacts as release archives.
- [ ] Each release attaches `conformance.json` for that version.
- [ ] `CHANGELOG.md` per package under `packages/<lang>/`, plus `spec/CHANGELOG.md`.
- [ ] Release checklist in `docs/release-checklist.md`: gates green, matrix regenerated, upstream
      lock noted, notices current, portal deployed from the same commit.

Acceptance: a dry-run release from a tag produces installable artifacts for Python, Rust and R and
downloadable artifacts for SQL, Axon and CDL. Risks: CRAN's vendoring and size rules if R ever links
Rust; avoided by D6.

## F8 — Working-group governance

**Depends on:** F4. **Size:** S. **Milestone:** M2.

- [ ] `docs/governance.md`: who may approve rule content, the review states a rule passes through
      (`draft`, `reviewed`, `verified`; defined in S8), and how disagreements about a rule's
      definition are recorded (as variants, per D5, not by overwriting).
- [ ] Issue templates: propose a rule, report an error in a rule, report a conformance difference.
- [ ] Decide and document the relationship to Open-FDD and open-control-library (cross-links,
      shared vectors, where to file issues).

Acceptance: an external contributor's rule proposal has a documented path to a decision.
