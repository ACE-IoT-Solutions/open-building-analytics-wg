# PostgreSQL 17 source-profile target

This standalone batch target evaluates the fifteen attributed Open-FDD AHU SQL
variants at commit `16b34032255f76fc4ff527c094c1b63f6f7085bd`. Its namespace stays separate from
the canonical G36 SQL pipeline; the normal harness now dispatches these declared
Source capabilities to PostgreSQL before canonical preprocessing.
PostgreSQL 17 is required; no DuckDB NUMERIC-equivalence claim is made.

```sh
OBA_POSTGRES_DSN=postgresql://localhost/postgres python -m packages.sql.openfdd_profile --root "$PWD" --rule openfdd.fc1 --input rules/openfdd/fc1/vectors/fault/input.csv --params '{"confirmationSeconds":0}' --output /tmp/source-result.json
OBA_POSTGRES_DSN=postgresql://localhost/postgres python -m packages.sql.openfdd_profile --root "$PWD" --conformance --rule 'openfdd.*' --output /tmp/source-report.json
```

The API is `evaluate(rule_id, timestamps, columns, parameters=None, root=..., dsn=...)`.
Columns contain canonical SI numeric values or missing cells. All required column
names must exist; optional columns bind to NULL when absent. Required shape does
not impose a nonnull assessment gate. Every supplied column must match clock
length. Numeric text and Boolean cells are missing, not coerced. CSV transport
accepts only ASCII decimal numeric tokens; original UTC timestamp text is checked
before parsing. Typed Unix seconds require a unique exact microsecond decode.
Nonzero submicrosecond evidence, duplicate clocks, unknown controls and lossy or
unrepresentable wire conversions are refused.

Parameters are explicit canonical finite binary64 numbers, not source literal
strings. Flow uses m³/s→L/s by one multiplication; confirmation uses seconds→minutes
by one division. The unchanged upstream renderer then resolves explicit masters,
child precedence and its actual integer-or-shortest-decimal literal text. Defaults
are not silently passed as explicit overrides. Effective literals and PostgreSQL
types, explicit keys, actual wire input values and exact integer-string microsecond
coordinates are returned in typed sourceExecution blocks. Numeric diagnostics stay
numeric series. Reserved equipment_id CSV labels remain strings, including
numeric-looking labels; distinct supplied identities are refused before SQL.

The original source queries perform all predicate, window, FC4 state/hour/mode,
forward-held confirmation and source-summary arithmetic in PostgreSQL. The added
SQL projection computes source-suppressed common counters and assessment status
from exact totals before hours conversion. Python handles transport and comparison
only. `sourceSummary` preserves nullable exact NUMERIC text, including display
scale. Common coverage is source held time, not sensor completeness; missing
measurements can produce raw false while time stays covered. Source coverage can
exceed active time and source fault percentage can exceed 100. These are screening
outputs, not proof of healthy equipment. Arithmetic errors return a typed refusal,
never a fabricated assessment. FC4 and confirmation are retrospective: no streaming
or canonical mode/test/smoothing semantics are claimed.

The optional local wheel exposes `oba-openfdd-sql` and the same API under
`oba_openfdd_sql`; use explicit `--root` for the selected source/corpus checkout.
The executing package must match that source mirror before and after evaluation.
Internal distribution metadata is development packaging, not publication or a
reserved public name. Build with `uv build --directory packages/sql/openfdd_profile`.
See `docs/evidence/openfdd-postgres-native/README.md` for exact acceptance evidence,
upstream attribution, preserved-source exclusions and remaining admission work.
