# HyperEnv migration and ontology profiles — 2026-12-21

## CI routing

The migration is merged into `main` in PR #56 (commit `88a725a11`) and `deploy`
in PR #57 (commit `a1f82f102`). Each change was based on its own target history;
the KG development history was not merged into either branch. All workflow jobs
now request ACE's HyperEnv pool, including R and release jobs. Native AMD64 R image
pins preserve the existing R versions; ARM pins remain available.

Actionlint passed on both complete target workflow sets. Shell syntax checks and
63 runner-selection/dependency/publication contract tests passed locally.
Five additional routing/fork-policy tests passed.
The two AMD64 OCI manifests were fetched and matched their digest pins.

The first remote smoke run, [50907026649](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/50907026649),
was received by the HyperEnv webhook and launched an EC2 instance. AWS evidence shows
the instance state machine timed out in `Preparing` and terminated the runner before
the GitHub job attached. Startup logs reached the GitHub-runner configuration stage.
The queued workflow was cancelled. There is no GitHub-hosted fallback.

The second attempt reached `Listening for Jobs` with matching labels. The verified
blocker was the shared Default group's `allows_public_repositories: false` setting.
The owner approved enabling public-repository access. Fork-PR entry guards were
merged first in PRs #58/#59; then only `allows_public_repositories` was changed to
`true`. Group visibility and workflow restriction settings were preserved.
The repository's server-side fork workflow approval policy was also changed from
first-time contributors to all external contributors, independently of editable job guards.

The final [smoke run, 50912227715](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/50912227715),
passed. It ran on an actual self-hosted x86 HyperEnv runner, prepared rootful Podman,
and executed the digest-pinned native AMD64 R 4.6.2 and R 4.5.3 processes. This verifies
runner routing and native runtime selection; the complete R scientific campaign was
not replayed by this smoke workflow. The first two queued attempts were cancelled.
See [runner operation](../ci/hyperenv.md).

## Ontology implementation

- Physical equipment concepts name ontology classes and executable SHACL application
  shapes. Single-/multi-zone VAV AHUs use actual S223 G36 class identities; generic
  heat pumps use S223 `HeatPump`.
- Original application shapes check air connections, supply-fan control, declared
  served-zone cardinality, water-coil structure, or terminal control/point requirements.
- Single-/multi-zone profiles cross-reject. Hydronic construction can overlap either.
- All 17 AIRCx point cohorts have Brick member classes and equipment-owner context.
  The collection remains a complete, commissioned, ordered observation collection.
- The portal's shared point-class filter finds requirements across AIRCx, APAR and G36.
  Source role names remain available as wire aliases and literal column requirements.
- JSON/RDF assets expose classes, application shapes, draft review state and source pins.
  The operating-evidence input remains a composite proof contract rather than an
  invented single sensor or Boolean conversion.

The S223 witness's 138 identity/hierarchy facts were checked against the exact,
hash-pinned external source. No upstream prose or normative SHACL bodies were
redistributed. These application profiles are an original screening subset, not full
Standard 223 validation or proof of Guideline 36 compliance.

## Local verification

- All 118 KG, SHACL, equipment and catalog tests passed, including actual ontology
  equivalence, structural cross-rejection and member ownership checks.
- Python type checking passed with zero errors and 13 existing ignored diagnostics.
- Ruff, frontend type checking, ESLint and formatting passed.
- All 97 native Python rule runs passed after adding the SHACL development dependency.
- All 256 frontend tests passed after refreshing scientific evidence through real runs.
- All 14 discovery/library browser tests and the mounted-path check passed, including
  the equipment/point identity disclosures and mobile, keyboard and theme checks.
- The current SDK wheel was built and installed into a fresh non-editable environment.
  All 27 Zone and 15 terminal profile cases passed, preserving their approved result rows.
- Python SZVAV/OA/CHW/CW profile reports were refreshed through the normal runners.

The current catalog retains four stale Rust and 97 stale SQL receipts from the
preceding work. R's 97 receipts need a full campaign refresh after the container
runtime-selection change; the two-version smoke check does not replace that campaign.
These are freshness gaps, not newly observed numerical failures.

Visual evidence: [equipment class and shape](2026-12-21-hyperenv-and-ontology/equipment-shape.png),
[shared Brick point requirement](2026-12-21-hyperenv-and-ontology/shared-point-class.png),
[dark theme](2026-12-21-hyperenv-and-ontology/shared-point-class-dark.png).

The repository-wide file-length check still reports only the preexisting, untracked
1,211-line cleanup inventory at `docs/reports/worktree-triage-20261219/worktrees.json`.
All authored files in this change are below 500 lines. Native Rust code and its
standalone bundle are unchanged; the bundle synchronization check passed.

Existing cards, registry names, vectors and numerical evaluators were not migrated.
KG1 domain approval, remaining source-defined signal mappings and the full site
applicability engine remain separate work. See [the profile contract](../kb/equipment-profiles.md).
