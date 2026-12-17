# Current normal conformance runs

At source epoch `c2d4dcbf`, actual normal producers passed:

| Producer | Implemented rules | Passing cases |
| --- | ---: | ---: |
| Python 3.13.14 | 97 | 3,405 |
| PostgreSQL 17.12 | 37 | 1,577 |
| DuckDB | 16 | 1,005 |
| Compiled Axon library | 59 | 1,769 |
| Generated CDL with native executor | 16 | 1,005 |

Each result was schema-checked, checked for unique membership and empty passing
differences, and compared with the current producer corpus digest before copying.
The SQL, Axon and CDL reports are refreshed in `conformance/results`. Python's
report is retained at its external path in `_generated/receipt.json`: the pending
CHW authority change also changes Python package metadata, so a final current run
is still required. No old report digest was rewritten to create these results.

Commands and outputs are retained in `/tmp/oba-normal-*-current-20261217*`.
The CDL run's complete graphs, execution metadata and exact executed binary remain
in `/tmp/oba-normal-cdl-artifacts-current-20261217`. Its actual runtime was rustc
1.99.0, recorded in every result; this run alone does not establish the minimum
supported toolchain. Axon metadata generation checked unchanged; its library was
rebuilt from maintained source before execution, with the previous artifact kept
in `/tmp/oba-axon-before-rebuild-current-20261217`.

PostgreSQL used a new task-owned Unix-socket-only cluster and stopped successfully
after the report. The current 85-rule R report remains bound to its independently
qualified source digest. Rust and the six named profile reports still require
final-source verification before the matrix and portal are refreshed.
