# Eight native SQL rules: independent saved-result review

The frozen RESET/TRIM and six economizer prototype rules passed all 425 original
cases on PostgreSQL and DuckDB, plus 14 original transport cases per engine.
This was one invocation, with no rebuild, retry, Source oracle call or expected
regeneration. The existing four schedule-rule proof was not replayed.

The [preparation evidence](../reset-econ-sql-artifact-preparation-20261218/README.md)
records the actual noneditable artifacts, default/positive/tamper controls and
source review. The scientific invocation used the same frozen source packet,
ledger SHA256 `21361e67e9759e734c31e9efbbb1d28a4eede3631d14857f8df8241a26ca9406`.
Each backend also passed six binary64 input controls, four exact decimal-division
controls and two selected-arithmetic controls. These establish the tested consumer
behavior; they do not establish a general numerical API.

Root independently compared all 878 saved original/transport bodies, visiting
20,254 nodes and 4,368 numerical leaves. Complete success bodies retain their
declared JSON kinds and binary64 values. RESET summary order is compared by exact
equipment identity; ECON arithmetic refusals use the existing code/state scope.
The reviewer also checked all 24 scalar controls, recorded child exits, input and
output hashes, runtime before/after equality and the owned PostgreSQL stop.
The saved reviewer imports only the Python standard library and makes no database
or evaluator calls. `review.py` and `receipt.json` retain its first passing result.

Raw CLI bytes and typed native fetches were saved before assertions and comparison.
All stages exited zero. The 300 pinned runtime records are identical before/after;
the owned server stopped with exit zero and no remaining postmaster PID file.
Actual PostgreSQL 17.12/UTF8/C/C and DuckDB 2.0.1 define this runtime scope.
External database/system dynamic libraries are not fully pinned; this is not
hermetic qualification or evidence for another platform.

The immutable external epoch is
`/tmp/oba-sql-reset-econ-native-first-20261218`, with original outer streams at
`/tmp/oba-sql-reset-econ-native-first.stdout` and `.stderr`.
The parent review is `/tmp/oba-sql-eight-native-parent-saved-review-20261218`.
Portable sealing, coherent twelve-rule integration, public production artifacts,
canonical capability changes and current report generation remain separate work.
No capability, card, corpus, dependency lock or published report changed here.
