# Rust hexadecimal zero: source-backed repair

The schedule/runtime occupancy parser rejected valid hexadecimal zero text when
the exponent exceeded `i32`, before checking whether the significand was zero.
For example, `0x0p2147483648` became unavailable numeric evidence instead of zero.
The occupancy helper consequently treated it as occupied, although zero satisfies
the governing unoccupied comparison. The repair validates complete exponent syntax,
returns signed zero before numeric exponent conversion, and uses arbitrary-precision
exponent arithmetic for nonzero significands. Float8 range guards remain in place.

Ten independent controls were frozen before observation or repair: four signed
zero spellings beyond `i32`, four malformed exponent/full-string guards and two
nonzero range failures. One component campaign called host libc `strtod_l`, actual
PostgreSQL 17.12 float8 casts and the exact pinned Open-FDD 16b `try_double` helper.
All 30 raw outcomes were saved before comparison. The four zeros retain their sign
bits with errno 0 and complete consumption. Malformed casts report 22P02; nonzero
range failures report 22003. The original helper returns NULL for those six guards.
No detector, candidate parser or original 525-case replay ran in that campaign.

The source campaign used UTF8/C/C, numeric locale C and an exclusive Unix socket
with TCP disabled. Its owned server stopped with exit 0 and no remaining pid file.
Parent review reread all 99 archived payloads, checked their sizes and hashes, and
rechecked all 14,773 actual runtime input files. The archive is retained at
`/tmp/oba-zerohex-precall-20261218/proof.tar.gz`, SHA-256
`f2e42682f0330d4d2a20df3811384626e904919701f3b2890d43a4e93abbad7d`.
System libc is identified through its actual shared-cache image/symbol metadata;
this is not an independently hashed OS image or cross-platform libc claim.

Three regression tests retain all ten controls. Before repair, the zero test failed
with `None` versus positive-zero bits; syntax and range tests passed. That first
failure is preserved. After repair, all 408 Rust 1.85 workspace tests, formatting,
strict workspace/all-target Clippy and the native CLI build pass. No canonical card,
golden vector, tolerance, dependency or other-language implementation changed.

`_generated/retention.json` records small literal source observations and checks.
The Rust code change invalidated its previous ordinary and named-profile reports.
Fresh evidence and its limits are recorded below. The full six-workplan goal remains active.

## Current report and delivery verification

The final native CLI passes the actual ordinary 97-rule/3,405-case producer and
all four named profiles: 253 SZVAV, 101 minimum-OA, 66 chilled-water and 21 condenser-water
cases. All 441 complete profile process outputs were retained before comparison.
Saved parent review verifies schema, source-derived membership, levels, current
digests and complete raw-body correspondence before literal report promotion.
The current runtime is Rust 1.85.0; the former reports used 1.85.1. Scientific
verdict rows remain unchanged. A first saved-review assertion incorrectly included
runtime identity in verdict equality; no evaluator reran to correct that assertion.

The standalone package check also found the earlier C9 attribution correction had
not reached its Rust bundle. Only the notice and its manifest entry were synchronized.
The preliminary refresh remains retained, and final report producers ran against
that synchronized package. Bundle and 1,736-file fixture checks pass. The final
Rust corpus digest is `4b248af50eadf6bfb84ffc3f4be4d46b4fd7f0e470ec274bd0547cafcc6933de`.

The rebuilt WASM passes all 1,005 independent canonical vector comparisons and
121 card definitions. Ten additional full schedule responses use unchanged literal
baseline expectations, justified by the observed scalar equivalence and independent
agent hand review. This supplements the original 525; those originals are unchanged.
The first observer stopped after 25 captured cases because it incorrectly required
original-only timelines. The sparse-expiry hand fixture requires a virtual point
at t=120, which the actual output correctly contains. Saved review checks that
point and the 25 golden outputs; the continuation evaluates only the remaining 980
plus the ten derived cases. The first failure remains retained.

After the notice synchronization, the final WASM differs from that qualified
artifact only in two attribution-hash strings. Reverting those two exact 64-byte
digests reproduces the entire prior binary. All wrapper, type and package files
are identical. Fresh checks of all 121 metadata definitions and six native
availability entrypoints pass; no canonical kernels were replayed for that
metadata-only rebuild. This is an exact-byte reuse argument, not a new timing claim.

The final matrix accepts all seven ordinary and eight named-profile reports.
The production portal builds successfully. Two Chromium tests exercise the editor,
actual worker and complete downloaded request/result for valid huge-exponent zero
and malformed exponent input. Literal exports are retained before comparison.
The first browser selection found no tests because of an incorrectly anchored
grep; its zero-evaluation failure remains, followed by the two passing tests.

All 942 declared public machine assets equal their built copies; the dist WASM
equals the qualified package. Deterministic gzip-9 sizes are 164,255 bytes for
the initial script, 226,842 including every worker's static graph, and 1,145,657
for WASM, below the 300 KiB and 2 MiB limits. The catalog truthfully retains
`worktreeDirty: true` because promoted generated outputs were uncommitted during
the build. No clean-checkout or same-commit release qualification is inferred.

Small source, command, failure and parent-review receipts are in
`_generated/final-refresh/retention.json`; complete process bodies and used binaries
remain in its external epochs. This does not establish a recut standalone SDK,
every native profile through WASM, fresh performance acceptance, or publication.
