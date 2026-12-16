# Schedule/runtime final local conformance

The seven reports are actual executions copied byte for byte from their final run outputs. Each report digest matched the current source after integrating the shipping RESET/TRIM changes. No evaluator was rerun or report digest rewritten for this integration.

Python and Rust each pass 3,405 cases; PostgreSQL, R and Axon each pass 1,418; DuckDB and CDL each pass 1,005. The 116-card matrix has 303 verified, 325 not implemented and 68 not expressible cells. Verification describes independent vector coverage, not source review or commissioned controls.

The matrix now obtains schedule/runtime case membership through the pinned source authority loader, including all 525 raw requests. Four targeted tests establish complete membership and rejection of missing cases, unknown cases and Level 1 evidence. Their original log and all prior execution failures remain in the integration proof archive maintained by the integration owner.

The receipt records the exact reports and matrix provenance, including its dirty-worktree flag. These local reports do not claim hosted CI or public deployment acceptance.
