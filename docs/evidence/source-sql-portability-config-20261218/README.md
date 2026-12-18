# Source artifact configuration for the maintained portability entry point

The maintained portability checker launches the ordinary SQL harness for each
backend. It inherited `OBA_SOURCE_SQL_PYTHON`, but the projection path and SHA had
no environment defaults, so the newly admitted twelve-rule producer could not be
configured through that entry point. This was found during source-only preflight;
no scientific run or failure was used to discover or repair it.

The harness now also accepts `OBA_SOURCE_SQL_PROJECTION` and
`OBA_SOURCE_SQL_PROJECTION_SHA256`. Explicit CLI flags keep precedence. The actual
argument parser is exposed for metadata tests; dispatch, output and evaluation
logic are unchanged. Three tests pass for absent configuration, typed environment
paths and explicit overrides. Ruff/format and explicit Python 3.13 types pass.
Actual metadata `--list` returns 121 cards and `--describe` returns the admitted
SQL card. No assessment, database or Source query was invoked.

This changes a pinned harness control, so the previously inspected 703 production
artifacts remain evidence for that epoch. A newly frozen successor projection and
artifact must precede the ordinary two-backend conformance campaign. No old
artifact or scientific report is relabeled by this change.
