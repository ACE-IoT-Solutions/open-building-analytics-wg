# OA-1 distinct renderer API controls — 2026-12-16

This separate probe imported the exact pinned Open-FDD renderer and called its
original `render` API once for each of the six previously frozen refusal controls.
All six directly raised the predeclared `builtins.ValueError` with the expected
message. No PostgreSQL query or native candidate was executed.

This observes the Python exception class that the original CLI deliberately
omits from argparse stderr. It does not rerun or repair the first 86-case
CLI/PG receipt: all six original consumer flags and first stderr remain unchanged
in [the original evidence](../oa1-postgresql-oracle-20261216/README.md).

The distinct first receipt and log are in `_generated`; `custody.json` verifies
the original receipt hash, all 371 frozen hand members and all 108 execution
source pins after this API probe. The reusable consumer is
`scripts/oa1_source/renderer_api_probe.py`. No expected body was edited.
Alias/precedence combinations are outside these six controls and remain a
separate compatibility gap.
