# Parent review of current AIRCx SQL production

The maintained ordinary producer completed once on the frozen `4836a2ab` source:
PostgreSQL 17.12 passed 2,455 cases across 85 rules; DuckDB 2.0.1 passed 1,883
across 64. Both reports have their exact source-derived membership, level 2,
schema, current SQL corpus digest and passing differences independently checked.
Their complete original bytes are promoted to `conformance/results/`.

The parent saved-only reviewer reauthenticates all 908 original case/expected Git
blobs against `cf7b67e80938a7cc7fde54a1bb944213ca13bf97`, independently expands the
hand-authored RLE inputs, and compares every complete AIRCx body from both actual
installed CLI sidecars. All 908 bodies match the current output schema and every
expected member, ordered array, primitive and declared numeric bit. The review
visits 1,385,838 nodes and 30,608 binary64 fields. These scientific cases contain
zero negative-zero expected witnesses; the separate six-input actual transport
calibrations cover signed zero, subnormal and maximum finite values.

The parent also streams and rereads the complete portable proof: 35,820 safe,
unique, regular payloads, 336,528,337 expanded bytes, every size and content hash.
The archive SHA-256 is
`abfd9461840666ec9af5cdbbb12800a9ae0cd75f14e33e95cf9a0c5e652362ec`;
its retained path and manifest hash appear in `_generated/archive-review.json`.
Modes and operating-system hermeticity are not declared by this archive.

The author's source/runtime/installed-artifact closure records zero drift, actual
787-member production payload equality, the no-Git installed gate, preaccess
controls and the owned PostgreSQL stop with exit zero. The original packer's
self-stdout bookkeeping failure and corrected seal remain separate evidence;
no candidate was rerun. Detailed receipts and prior-family raw sidecars are in
[the production handoff](../aircx-sql-production-qualification-20261218/README.md).

This establishes the seventeen AIRCx SQL implementations on the two stated
engines. The remaining 21 PostgreSQL-only source definitions do not acquire
DuckDB support, and PostgreSQL 14 compatibility is not proved by a 17.12 run.
Rule definitions remain draft educational screening logic.

Validation: saved-only independent bodies/schema/membership review and full
archive reread pass; reviewer Ruff and format checks pass. No evaluator or
database call is made by the parent review.
