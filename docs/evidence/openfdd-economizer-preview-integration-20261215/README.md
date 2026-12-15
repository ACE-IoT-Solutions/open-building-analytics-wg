# Built-preview economizer test integration

Test-only overlay on Root composition `f3d75943`. Product runtime, kernels,
vectors, capabilities and performance budgets remain unchanged. Original specs
and config are retained under `_generated/preimages`.

Tests default to positive execution for the six registered Rust cards.
`ECONOMIZER_POSITIVE=0` or `ECONOMIZER_NEGATIVE=1` retains explicit negative mode.
`ECONOMIZER_BASE_URL` selects a preview; focused config defaults to isolated4256.
Root's full-suite config and user4173 are untouched.

The test-only helper observes the actual workspace worker URL, replaces the
single URL expression in the unchanged production runtime.ts, then erases types
with the existing TypeScript compiler. No method or FDD arithmetic is rewritten.
The protocol client runs only in Playwright evaluation: no product hooks, shipped
test assets, source-server imports or fabricated worker results. Observed absolute
URLs preserve mounted prefixes and are attached to applicable test results.

Root's genuine built preview4255/WASM
`b54b960e9e7ccb62a0ba0d6071f2763efc8984441de13e8265365d8ab195b653`
passed13 functional tests by default, including355 exact native cases, preflight,
real app/examples, native parameter changes, privacy, mobile/keyboard/axe and104
prior pages. Three final transport tests passed after URL attachments were added.
The original2k/100k budgets and sample counts are retained for Root's quiet run.

First failures are preserved: built preview cannot import `/src/runtime.ts`;
stale generated schema types initially blocked build; a root-cwd invocation failed
because existing fixture readers expect web cwd. Local generated build outputs
were refreshed for build only and restored before commit. One broad functional
grep accidentally selected100k under backend load; its non-quiet run is retained
and excluded from timing acceptance. No2k cohort ran and no new timing acceptance
is claimed. Root owns whole-suite/mounted acceptance and quiet measurements.

Generated logs/preimages retain machine output verbatim and are exempt from the
authored-source length limit. No merge, push or publication is included.
