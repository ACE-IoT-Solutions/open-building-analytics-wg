# Conformance entry point includes every registered profile

`make conformance` now runs all three registered profile producers for both Python
and Rust and supplies all six reports when rebuilding the matrix. The separate
`make conformance-profiles` target runs those producers without a database.
The full target still requires PostgreSQL through `OBA_POSTGRES_DSN`. The redundant
DuckDB invocation was removed because the portability checker executes both engines.
CI and deployment already invoke this entry point.

The saved dry run was checked against the exact registry, manifest hashes, native
CLI dispatch and existing actual reports. An actual matrix rebuild completed with
118 rules, seven normal reports and all six profile reports. Every matrix field
except its actual production commit equals the retained matrix; Markdown is byte
identical. No native producer was replayed for this orchestration-only change.
The existing source-qualified reports remain authoritative for numerical execution.

Independent source review checked the routes, manifests, SQL engine execution and
CI/deployment environment. The existing matrix-exit regression suite passed all14
tests in3.66seconds. Observer setup corrections are recorded in the receipt:
Rust dispatch uses the cargo token; the build commit is actual context; uv's inherited
VIRTUAL_ENV warning identifies the correctly selected project environment. These
corrections changed no candidate, expectation or report.

The separate primitive archive receipt is saved-only custody evidence for all442
payloads. It does not admit FCU detectors or close their outstanding global scope.
This change does not complete the six workplans, remaining catalog breadth,
performance gates, installed-artifact qualification or publication.

Portal generation now publishes all six literal profile-report mirrors. The initial
length check rejected four new generated mirrors; its exact allowlist now includes
only those four destinations alongside the existing two CHW mirrors. All six
public files are byte-identical to actual producer reports. Full make lint passes,
including Ruff, types, authored-file length and links. No runtime semantics changed.
