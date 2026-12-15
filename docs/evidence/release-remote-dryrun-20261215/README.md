# Remote six-language release dry run

The actual GitHub workflow run 49631809092 passed on clean main commit 03f122d0.
It built and independently installed all six distributions. All publication and
publication-preflight jobs were skipped. No tag, registry publication or external
publisher configuration was created.

Root downloaded the original artifact, verified its complete ZIP checksum, and
ran the standalone release verifier outside package imports: all 23 distribution
files match the checksum manifest and native receipts. The downloadable artifact
files and 76 original native proof/log members are retained here. Logs remain
byte-exact in gzip archives with explicit source-member and decoded hashes.
The 548 MB original ZIP remains at the external path in `receipt.json`; only
rebuildable compiler caches inside it are omitted from this repository copy.

The connector could not materialize the large ZIP. The first CLI stream stopped
at host ENOSPC; its partial hash and exact error are preserved. After removing
completed task compiler caches, the second download matched the GitHub checksum.

This proves the ordinary dry-run feature at its 110-card, 88-native source state.
VPACC and RESET/TRIM have separate later proof batches. Namespace reservations,
r-universe registration, trusted publisher configuration and actual publication
remain pending.
