# RESET/TRIM hosted failure and reviewed optimization

The first hosted web job, run 49704465481, failed: RESET worker p95 was
10.4 ms against 5 ms; full native parameter-to-200-row table p95 was 42.6 ms
against 16.7 ms. Its separate stale 110-card assertion also failed with 112
cards. The original log is retained. These hosted failures remain failures.

The reviewed change removes redundant arbitrary precision multiplication by
one when adding equal-scale decimal units. Mixed-scale arithmetic remains
unchanged. Pending UI edits retain only inaccessible presentation cells until
a complete fresh native snapshot arrives, avoiding an empty-cell DOM patch.
Tokens, row identities and exports are invalidated; errors and Clear empty
cells. Every fresh native field and all original evaluation work remain.
The census test retains exact full catalog equality.

Independent review of source 118b6742 and standard shipping WASM fbadb438
passed 1005 canonical vectors, 270 RESET/TRIM transport cases, 16 browser
checks, full 2000-row field comparisons and 100000-row capacity/export.
Rust tests include 169 original-formula decimal comparisons. Actual fresh
Rust conformance passed 2880 cases; all seven reports remain current.

After explicit Root quiet authorization, the FIRST new-artifact local campaign
passed all three unchanged original tests: RESET/TRIM worker p95 3.8/3.7 ms,
DOM p95 8.7 ms, and full 100000-row export with last row reachable and zero
outbound requests. All 25 measured worker samples per rule and 20 DOM samples
are retained. No retries, outlier removal, budget or endpoint changes occurred.
44592 source/report/package/build hashes matched before and after. Hardware
was Mac16,8, 14 logical CPUs, 48 GiB, default macOS scheduling without CPU pinning.
This local result does not establish hosted performance acceptance.

The archive contains original hosted logs, author checks, independent review,
all raw local samples, hardware/quiet authorization and frozen file inventories.
These are educational reference screening rules, not commissioned controls.

The separate installed-core archive records Root’s actual Rust 1.85 package
extraction and external consumer: 2880 full cases, 112 exact cards, all 70 RESET
literals, typed guards and artifact tamper checks passed against the new source.
The crate SHA-256 is recorded in the receipt; earlier package receipts remain
historical rather than evidence for this modified Rust source.
