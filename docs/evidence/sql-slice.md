# SQL slice verification

Measured 2026-12-13 against the current hand-authored slice vectors:

- DuckDB 2.0.1: 71 of 71 Level 2 vector cases pass, including exact per-sample raw and confirmed
  series and every summary field.
- PostgreSQL 17.12: the same 71 of 71 cases pass using the identical SQL files.
- Shared fragment examples: 22 of 22 tests pass (eleven cases on each engine). Hand arithmetic is
  included in test comments for held intervals, confirmation, weighted smoothing, gap resets,
  holdoff/coverage floor, equipment off, empty input and a last sample with no time interval.
- SQL harness, SQL tests, portability script and type-check wrapper pass Ruff and pyrefly.
- The portability script denies known nonportable syntax and executes all golden cases on both
  engines. It requires a PostgreSQL DSN; absence cannot produce a successful portability claim.

Reproduce:

```sh
OBA_POSTGRES_DSN=postgresql://user@localhost/database uv run pytest packages/sql/tests -q
uv run python scripts/check_sql_portability.py --dsn postgresql://user@localhost/database
```

Reports are written to conformance/results/sql-duckdb.json and sql-postgres.json. The canonical
SQL matrix input is conformance/results/sql-duckdb.json. Native SQL files contain all rule and temporal
logic; the Python harness only validates and transports inputs, binds parameters, and compares
outputs. A `params` relation is used without template rendering.

These checks verify the stated draft OBA semantics and independent vectors. They do not certify
agreement with a licensed Guideline 36 edition, external content review, or production controls.
SQL2–SQL4 are not implemented by this slice.

The final71-case corpus also includes an independently derived holdoff/missing-pressure case and
FC4 invalid-state cases. Holdoff activation now survives missing predicate data while run proof
remains known true; missing data still resets predicate-window history and confirmation. FC4
accepts only operating states1–5 and treats other finite values as unknown evidence. Reports carry
the exact current specification/card/vector corpus digest.

Native SQL now expands G36 mode-suppression expiry and bounded-test start/expiry inside eligible
original held intervals. All71 shared cases pass on both engines, including sparse events, future
mode timestamps remaining missing, exact expiry boundaries, test-duration limits and gap behavior.
Original-only series and full-timeline summaries are compared separately by the harness. SQL timer
fragment arithmetic additionally verifies partial intervals that begin/end without original samples.
