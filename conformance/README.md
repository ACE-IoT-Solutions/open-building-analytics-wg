# Shared conformance contract

Workstream S owns vectors and the runner contract. A native implementation consumes authored
CSV inputs, applies declared parameter overrides and compares against independently justified
expected output. It must never generate expected output from itself.

Each runner accepts `--rules <id-glob>` and `--out <results.json>`. Exit 0 means at least one case
ran and every selected case passed. Nonzero means a failure, unsupported selected implementation,
invalid input or no implemented selected cases. The Python runner skips only cards whose declared
Python status is `not_implemented`; an unknown kernel that claims `implemented` or `verified` is
still attempted and must fail, rather than disappearing from evidence. The report follows `results.schema.json`: language, optional
engine, exact corpusDigest and a result per rule/case with level, pass, differences, implementation
version and runtime version. A failed case has human-readable difference detail. Cases are isolated;
state cannot leak between them.

Current commands from repository root:

```sh
uv run python -m open_building_analytics.conformance --rules '*' --out conformance/results/python.json
cargo run -p oba-cli -- conformance --rules '*' --out conformance/results/rust.json
uv run python packages/sql/harness/run.py --engine duckdb --rules '*' --out conformance/results/sql-duckdb.json
uv run python packages/sql/harness/run.py --engine postgres --rules '*' --out conformance/results/sql-postgres.json
uv run python conformance/build_matrix.py
```

PostgreSQL requires the harness's connection option/environment; see `packages/sql/README.md`.
The other current producers are native R, Axon on Haxall and CDL execution:

```sh
Rscript packages/r/conformance/run.R --root . --rules '*' --out conformance/results/r.json
uv run python -m packages.axon.runner --rules '*' --out conformance/results/axon.json
uv run python -m packages.cdl.generator.run --root . --artifacts packages/cdl/build/canonical conformance --out conformance/results/cdl.json
```

See the [R](../packages/r/README.md), [Axon](../packages/axon/README.md) and
[CDL](../packages/cdl/README.md) setup instructions before running these commands: R card
metadata must be synchronized, Axon requires its pinned runtime and compiled library, and CDL
requires its generated execution artifacts. CI imports their actual reports from their package
jobs; `make conformance` refreshes Python, Rust and both SQL engines, then runs
`make conformance-profiles` before rebuilding the matrix with the maintained named-profile reports.
The profile target runs Python and Rust for the registered SZVAV, minimum outdoor air and
chilled water contracts. It also checks condenser-water public availability and refreshes its
Python/Rust reports when admitted; those are separate from global source-rule cells. The current
four profile pairs total eight reports. A ninth report covers the separately admitted
[utility SI aggregate profile](../docs/evidence/utility-si-public-admission-20261218/README.md).
Its explicit `make conformance-utility-si` target requires `OBA_UTILITY_PYTHON` pointing
to an interpreter with the installed SDK, owned PostgreSQL 17.12 socket/user and a
fresh raw-output directory; it does not start a server or select the editable source SDK.
PostgreSQL must be available through `OBA_POSTGRES_DSN` for the full
target; the profile target alone does not require a database.
These seven reports represent six language columns. Native coverage differs by family and engine;
the [matrix](matrix.md) is authoritative. In particular, Source PostgreSQL profiles do not imply
DuckDB support, and draft cards with unavailable implementations remain explicit gaps. The
[current workplan audit](../docs/evidence/plan-verification-20261215/README.md) separates executable
coverage from metadata, source review and release acceptance.

Level 1 compares summary status, reason and durations; Level 2 also compares raw and confirmed
arrays. The global slice requires Level 2. Named profiles have separate manifests and reports:
SZVAV requires Level 2, while minimum outdoor air and chilled water require aggregate Level 1.
Their reports establish only those named contracts, never global rule coverage or sample faults.
Duration tolerances come from each case; booleans, nulls, status and reasons compare exactly.
The portable SQL profile requires both DuckDB and PostgreSQL reports; cards declaring a bounded
engine-specific profile require the engines named by that profile. A future summary-only
implementation must add an explicitly reviewed Level 1 exception to the contract and card.

`provenance.corpus_digest(root)` hashes shared specification, cards, vectors, the report schema
and provenance helper. Passing a language additionally includes that package's maintained sources
and relevant root manifests/locks (Python/SQL: pyproject+uv.lock; Rust: Cargo.toml+Cargo.lock).
The canonical hash input is sorted relative paths and bytes, separated by NUL delimiters.
Reports carry their language digest; the matrix carries both shared and per-language digests.
Current scoped reports also carry per-rule fingerprints. Implementation changes invalidate
their dependent rule/language scopes; card/vector changes affect their own rules, and shared
semantics propagate to their dependents. Portal/display changes do not expire native evidence.
See [changed-input CI](../docs/ci/incremental.md) for execution selection, preserved historical
gaps and explicit full audits.
The exact suffixes and excluded build directories are defined in `provenance.py`; generated matrix
outputs are excluded to avoid hash cycles. Release gates regenerate reports from the same commit
that packages are built from.

The matrix builder validates reports before merging and requires exactly one result per case in a
report. It rejects duplicate case rows and a passing result with differences. Missing reports,
missing cases, unknown cases, stale corpus digests, wrong levels and failed cases cannot verify a
language cell. Regression-basis vectors never establish conformance. A language cell describes
vector behavior; overall card review status remains independently `draft`, `reviewed` or `verified`.

The matrix CLI writes both artifacts even when cells fail, then exits 1 if any cell is `failing`.
Legitimate `not implemented` and `not expressible` gaps do not fail the command. Thus missing,
stale or failed evidence for a claimed implementation cannot leave `make conformance` green.

Generated `web/public/conformance.json` is the portal artifact. `conformance/matrix.md` is a compact
review artifact; both are rebuilt from the same evidence, never edited manually.
