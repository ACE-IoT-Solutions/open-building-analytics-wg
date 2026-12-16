# RESET/TRIM native integration baseline

This private batch implements the fixed OpenFDD PostgreSQL RESET-1 and TRIM-1
profile in Python and Rust. Both cards remain draft. Only their exact Python and
Rust batch paths are admitted; SQL, R and Axon remain unavailable, and the exact
retrospective profile has no admitted portable CDL representation.

Both original blind candidates passed the first 70 independent hand cases before
production integration. Independent API review then found a Rust JSON-kind bug:
serde's reserved number key could turn an ordinary object into a number. The
original failures remain preserved. A separate local ingress correction now
passes all 270 frozen controls through actual public Python and Rust APIs,
without availability substitutions. Source-card, schema and custody reviews
also pass. Scientific kernel, clock, float and numeric operations are unchanged.

Installed Python, extracted Rust core and installed CLI pass all 2,880 native
cases, including the 70 literal RESET/TRIM cases. Python passes with both existing
loaders; this family retains its original JSON requests. The portal's native
70-case replay and JSON-kind controls pass, as do mobile, keyboard, accessibility
and privacy checks. Original source authority and all hand expectations remain
unchanged. Peer archives and capability preimages are under `_generated`.

This is an intermediate local baseline, not completion or deployment acceptance.
The first quiet timing cohort failed unchanged budgets: worker p95 was 12.1 ms
for RESET and 11.7 ms for TRIM against 5 ms; complete chart p95 was 26.8 ms against
16.7 ms. The 100,000-row capacity check passed. First samples, contexts and exact
timed assets are preserved separately; later lexical scanning changes are still
untimed. Native ingress profiling and a reviewed transport correction are next.

All seven canonical reports are intentionally stale until the final source freeze.
The first metadata integration cohort had 1,145 passes and 14 old fixture/schema
assumptions failing; their scoped corrections are being verified separately.
R catalog checks are still completing on the two supported runtimes. Complete
integration checks, fresh reports, hosted CI and public acceptance remain pending.
