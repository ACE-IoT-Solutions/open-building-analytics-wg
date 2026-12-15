# Public 104-card acceptance — 2026-12-15

The deployed site passed **55/55 functional browser checks** (15 files, zero retries),
preserving all 41 previous public checks and adding 14 C6 checks. The separate
canonical driver passed all 1,005 frozen outputs, 16 exact CDL clipboard copies,
16 original vector downloads, the pass-to-fault interaction, and license HTTP 200.
No product failures or page errors were found.

The default public `conformance.json` returned HTTP 200 with build commit
`65e3d8c5e6def3cd20af3f0bc415d891ec4498a5`, source tree
`50c4457ce977587f51c084a9b1211c5553d081f3` (reviewed source `bbd0256a`).
Manifest SHA-256: `3ad0787867ada73dcff44fcc5d514fd3551029abaa8e8e45af263e61fae43247`.
Its 104 cards include 82 with verified Python/Rust; matrix cells are 273 verified,
291 not implemented and 60 not expressible. Deployment run `49536022343` and CI
run `49530474833` identify the supplied release gates.

Actual discovered public workers evaluated 351 APAR, 413 Source, 179 screening
successes plus four typed 22003 refusals, and all 454 C6 frozen literal/RLE cases.
The C6 comparator checks every key and all ten result fields recursively with
`Object.is`, retaining F64 signed-zero behavior, microsecond strings and hex witnesses.
All 17 C6 pages performed native evaluation. Qualified CSV, exports, exact raw
parameter text, invalidation, stale receipts, configuration-before-CSV checks,
injection guards, privacy and light/dark mobile axe checks passed.

The [asset receipt](_generated/artifact-screenshots.json) records HTTP status,
byte counts and SHA-256 for genuine worker/import/WASM requests discovered from
the public page. No artifact filename was hardcoded. Desktop and 390px mobile
C6 result screenshots and a canonical rule workspace screenshot were visually
inspected; their recorded URLs identify actual rule pages. The ACE spearheads
and welcomes-organizations prose was verified on the existing `#about` route.

Initial driver errors are retained, with reasoned fixes in
[adaptations](_generated/adaptations.json): relative download URL resolution,
worker readiness, and screenshot route/readiness assumptions. Final raw logs,
Playwright JSON, canonical receipt, fixture hashes, screenshots and the external
driver archive are in `_generated`; their hashes are in [sha256.json](sha256.json).
The previous 87-card driver and evidence remain untouched. Generated raw logs,
fixture snapshots and archive contents are retained as evidence and may exceed
500 lines; authored modules remain below that limit.

No public capacity or timing cohorts were run; local/CI timing gates are separate
from public network latency. These are educational reference screening rules,
not commissioned controls. This receipt makes no overall workplan completion
claim. Only the quiz remains deferred in this acceptance scope; no analytics or
outreach was performed. Runtime, remote/main and published content were unchanged.
