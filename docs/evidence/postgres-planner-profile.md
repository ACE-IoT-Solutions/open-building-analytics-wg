# PostgreSQL temporary-table statistics audit

2026-12-13. Investigated PR 3 run 49132918157 without cancelling or restarting its live jobs.
The conformance job 151139987832 completed successfully; logs show PostgreSQL's 71-vector run
from 16:16:40 to 16:22:25, about 5m46s, compared with about 8s for DuckDB. SQL job 151140056363
remained live at its portability step during investigation and was polled by its existing handle.

## Isolated local evidence

Profiled FC1 and FC4 `fault` vectors using the existing project PostgreSQL 17.12 cluster on
localhost port 55432. Each configuration used a fresh connection and only temporary history,
params and native pipeline views. The selected queries were the harness's actual series and summary
SELECTs, inspected using `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`. Numeric records are in
postgres-planner-profile.json. No rule predicates, thresholds or expected values changed.

| Rule/query | Before estimated cost | After ANALYZE estimated cost |
| --- | ---: | ---: |
| FC1 series | 4292996401.97 | 57.82 |
| FC1 summary | 4292937872.47 | 58.90 |
| FC4 series | 7295171849.48 | 88.16 |
| FC4 summary | 7295113319.98 | 89.25 |

The local server reports `jit=on`, `jit_above_cost=100000`, and inlining/optimization thresholds
500000, but **pg_jit_available() is false** in this Homebrew build. Consequently local on/off timing
cannot establish LLVM compilation cost. No JIT information appeared in the local EXPLAIN JSON.
The tiny un-analyzed table estimates exceed the normal compilation thresholds by orders of
magnitude; this supports, but does not prove, expensive JIT as the Linux container cause.
Local execution times were milliseconds in every configuration; those timings are not presented
as a measured Linux speedup. A fresh Linux CI run is required to establish actual runtime improvement.

## Corrective action and verification

The harness now runs `ANALYZE history` and `ANALYZE params` immediately after loading both temporary
relations and before executing native views. Both DuckDB and PostgreSQL accept these statements.
This supplies correct statistics and preserves each engine's normal optimizer/JIT configuration;
it does not disable JIT or alter any rule SQL. Canonical result files were left untouched during
the isolated checks to avoid racing concurrent packaging changes.

- DuckDB: 71/71 golden cases passed.
- PostgreSQL: 71/71 golden cases passed.
- Native SQL fragment tests: 22 passed.
- Ruff lint and formatting passed for the changed harness.

Re-run the existing portability command after all branch edits settle to produce fresh canonical
reports. Compare the next Linux run's PostgreSQL step duration with the old run; successful local
results alone do not establish remote performance.
