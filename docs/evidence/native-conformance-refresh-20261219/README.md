# Native conformance refresh, 2026-12-19

This campaign replaces obsolete global evidence with actual native executions.
It does not establish commissioned control behavior or full guideline compliance.
The wider workplans remain separate from this evidence refresh.

## Native replay results

| Backend | Rules | Passing comparisons |
|---|---:|---:|
| Python | 97 | 3,405 |
| Rust | 97 | 3,405 |
| R 4.6.2 | 97 | 3,405 |
| SQL / PostgreSQL 17.12 | 97 | 3,405 |
| SQL / DuckDB 2.0.1 | 76 | 2,833 |
| Axon / Haxall 4.0.7 | 59 | 1,769 |
| CDL/CXF | 16 | 1,005 |

These are 19,227 passing native comparisons, including overlapping vectors across
languages and SQL backends. They are not 19,227 distinct independent expectations.
Second Python and Rust invocations reused all 97 rules, executed zero detectors,
and preserved their report bytes exactly.

R also passed 2,041 assertions, its eight provenance rejection controls, and
`R CMD check` with `Status: OK`. Its tested generated catalog was synchronized
back to the repository: 127 cards and all 1,039 source-manifest files match.
The broad Python sweep covered the complete collection in ordered checkpoints:
6,755 passed, five skipped, and the one retained schema failure described below.
SQL tests: 1,306 passed and 1,437 skipped; Axon: 163 passed; portal: 244 passed;
evidence gates: 101 passed. CDL independently matched the native Python trace on
all 1,005 cases and validated 2,010 canonical, 32 default and six handwritten graphs
with the published CLI.

## Execution and custody

`conformance/results/` contains the native global reports. Named evaluation
profiles remain in `conformance/profile-results/`; their results do not promote
unimplemented global contracts. The 69 CDL/CXF exclusions remain not applicable.

Python, Rust and SQL execute through `conformance.incremental`, selecting one
rule at a time with `scripts/refresh_native_reports.py`. Each subprocess writes
its own report before consolidation. The consolidator preserves actual rows and
captured rule digests, rejects duplicate identities and mixed execution contexts,
and omits evidence whose captured inputs have changed. A process failure without
a native report is retained in the campaign journal, never converted into cases.

R uses the pinned 4.6.2 container, installed package provenance checks and the
native R runner. Axon uses the compiled handwritten Haxall/Xeto library and its
pinned image. CDL uses the generated execution graphs, with an independent Python
trace comparison and the separately installed published `cdl 0.2.0` validator.

SQL uses actual DuckDB 2.0.1 and a task-owned PostgreSQL 17.12 cluster. PostgreSQL
listens only on a private Unix socket. JIT was disabled on that isolated cluster
to reduce repeated tiny-query compilation; numerical comparisons and tolerances
were unchanged. Native APAR, AIRCx, VPACC and twelve-rule source-SQL artifacts were
built from committed repository source and installed in a separate Python 3.13
environment. PostgreSQL-only ABIs are not claimed as DuckDB implementations.

Raw receipts, wheels, process logs and failed attempts are retained locally under
`/private/tmp/oba-native-refresh-20261219`. The generated campaign inventory
records the report identities, counts and checksums committed with this refresh.
The local directory is an execution receipt store, not a portable release bundle.
Single-rule replays now accept an exclusive retained work directory, so a native
failure before report emission keeps its child stderr and observations. Multiple
pending rules cannot share that directory. Subset campaigns retain current peer
reports without changing their rows or input fingerprints.

## Blockers corrected

- Axon's image build sent the whole repository, including Git history, into its
  build context. The context now contains only the checksum-pinned runtime tree
  consumed by the existing Containerfile. The rebuilt native library passed its
  actual replay.
- R's catalog assertions expected 121 cards. They now assert the current 127-card
  inventory and the six additional unsupported native entries.
- R's positive CLI identity controls replayed the entire corpus twice. They now
  execute one real native rule each; the main numerical replay still checks all
  97 rules. Source-family diagnostic bodies are exported during that replay,
  replacing a redundant export through an older generic-only API.
- The twelve-rule source-SQL admission guard compared the current whole schema
  directly with an earlier snapshot. It now peels the existing authenticated
  terminal, Zone and utility schema postimages before making that comparison.
  Unknown edits still fail before installed arguments or database execution.
- PostgreSQL source qualification requires exact C/C collation. The first owned
  database used C.UTF-8 and was refused. A second UTF8/C/C database satisfies that
  existing guard; the refusal and both runtime identities are retained.
- The terminal setback observer used private pandas module paths where the typed
  contract specifies public nominal names. Exact known pandas types now use
  those names; unknown subclasses retain their full identity.
- Terminal interval publication implicitly downcast an object series through
  `fillna`. Boolean reindexing now supplies `False` directly, retaining the same
  forward-hold durations without the pandas warning. Only the changed native
  module's physical contract hash was updated; independent expected observations
  and numerical tolerances were preserved.
  The 15 passing native observations remain unadmitted: the separate terminal
  candidate gate still reports unverified and grants no conformance credit.
- Two older APAR metadata assertions assumed an earlier diagnostic and no Axon
  implementation. They now check the current exact rejection and an explicit
  unavailable-capability fixture.

## Interpretation

The broad Python sweep exposed a separate, retained failing metadata control:
`test_procedural_namespace_cannot_become_a_canonical_or_source_expression`.
The current schema accepts an added foreign `vpaccOperand` on the teaching math
symbols of `openfdd.zone-co2-hi`, `openfdd.zone-temp-sp`, `openfdd.zone-rh` and
`openfdd.vav-2`. No numerical implementation is credited by that field. The
negative test remains unchanged and failing. Fixing the shared schema requires
its own custody migration and requalification; this refresh does not waive it.

Older CHW tests were updated to the registered authority's existing frozen schema
witness, the existing overwrite refusal, and preservation of current foreign
profile registry entries. The authority resources and expected numerical bodies
were not changed.

A passing report establishes coverage of its independent vectors at the declared
contract level. It does not establish universal equivalence across languages or
source profiles. Source review state, global contracts and named profile
qualification remain distinct. Report age alone does not invalidate scoped
proofs; changes to their captured scientific inputs do.
