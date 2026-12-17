# Private FCU numeric primitives — source checkpoint

These are handwritten, engine-native arithmetic helpers, not an FCU detector,
public admission or evaluated SQL. All global capabilities remain unavailable.
No PostgreSQL/DuckDB setup, SQL parsing/DDL or probe has run for these files.

PostgreSQL source load order is `postgres-parts.sql`, `postgres-underflow.sql`,
`postgres-overflow.sql`, `postgres-operations.sql`. DuckDB uses `duckdb.sql`.
Each creates only the fixed `oba_fcu_primitive` namespace in a NEW OWNED private
qualification database/connection. No replace/drop/ambient database is assumed.
Both expose `op_add`, `op_sub`, `op_mul`, `op_div`, `finite_value`, `signed_zero`
and `signed_infinity`; decoder/guard functions are PostgreSQL internals.

Arguments are typed binary64 operands. Missing operands return SQL NULL. Nonfinite
input operands return NULL: this is a finite-input primitive interface, not an
arbitrary-NaN-payload propagator. Finite operations can RETURN internal IEEE
infinity or NaN. No public JSON number may expose them. A finite dependent-value
consumer rejects them separately; an unbounded mean-selection threshold can
remain a valid guard. Zero division is explicitly classified inside the primitive;
source W0/scale0 paths must still bypass division in the future detector.

PG uses float8send bytes, exact <=53-bit BIGINT significands, INTEGER exponents,
integer-to-NUMERIC cross-products and exact powers0..106. No float-to-NUMERIC
projection, decimal replacement arithmetic, C extension or foreign evaluator.
The underflow/overflow source proofs and frozen42 hand controls are retained in
`docs/evidence/fcu-sql-intake-20261217`. Guard saturation bounds avoid large shifts;
no finite operand range is excluded. Native operators execute only in the remaining
finite-result branch. Each PG function fixes its local search_path; MATERIALIZED
parameter/flag relations are intended evaluation barriers, not yet proved by a run.

Before any execution, review exact DDL/source pins and independent controls.
Future primitive proof must cover actual byte extraction, NUMERIC/BIGINT types,
power endpoints, ties/neighbours, signed zeros, overflow/underflow consumers and
literal/parameter/column forms to expose constant folding. Additional null,
nonfinite-input and zero-divisor behavior is declared here but not covered by the
42 finite hand cases; freeze independent boundary controls before those probes.
No passing flags alone establish exact result bits or full FCU conformance.
