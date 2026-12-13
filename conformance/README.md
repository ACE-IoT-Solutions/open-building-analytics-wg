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
Other language runners are not implemented yet and their cells remain `not implemented`.

Level 1 compares summary status, reason and durations; Level 2 also compares raw and confirmed
arrays. Every currently implemented runner produces series, so the slice requires Level 2.
Duration tolerances come from each case; booleans, nulls, status and reasons compare exactly.
The SQL cell currently requires both DuckDB and PostgreSQL reports. A future summary-only
implementation must add an explicitly reviewed Level 1 exception to the contract and card.

`provenance.corpus_digest(root)` hashes shared specification, cards, vectors, the report schema
and provenance helper. Passing a language additionally includes that package's maintained sources
and relevant root manifests/locks (Python/SQL: pyproject+uv.lock; Rust: Cargo.toml+Cargo.lock).
The canonical hash input is sorted relative paths and bytes, separated by NUL delimiters.
Reports carry their language digest; the matrix carries both shared and per-language digests.
An implementation-source change invalidates exactly its language's cached evidence; a semantic,
card or vector change invalidates every language. Re-run affected runners after changes.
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
