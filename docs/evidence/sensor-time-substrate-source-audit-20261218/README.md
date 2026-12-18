# Source time-substrate call-site audit

The Rust peer found a concrete library-operation difference: Source pandas3.1.2
TimedeltaArray.total_seconds splits integer seconds/residual and applies a bounded
nextafter guard; project-native pandas2.3.3 directly divides asi8 by periods per
second. This is a source observation, not an observed new detector mismatch.
The original124 bounded cases and all dated evidence remain unchanged.

Three native call sites reach this vector operation: evidence.holds (forward
eligible holds and every dependent summary), evidence.confirm (gap/reset test),
and sv_spike.masks (adjacent valid-sample silence eligibility). Exact original
counterparts/line/file hashes are pinned in the ledger. Original cookbook882 is
SV-SPIKE; cookbook1949 is unrelated WX1 and is excluded. The reachable base hours
and evidence summaries call the same eligible-hold helper, so their dependency
is explicit even though they contain no direct total_seconds token.

Two different source conversions must remain different. Cookbook374–380 and
native timeline.seconds deliberately normalize epoch storage to ns, cast the
absolute tick integer to binary64, then divide by1e9. Runner111 and native weather
age subtract int64 UTC arrays first, then divide by1e9. Neither is the vector
TimedeltaArray.total_seconds algorithm. No blanket replacement or precision
improvement is authorized; operation order is part of this source contract.

The peer owns the separate independent duration worksheet in the retained Rust
lane, with each unit, ordinary positive/negative subsecond values, >2^53 ticks,
RN-even/Fraction bits, nextafter guards and NaT semantics. Source floor/residual
cancellation for ordinary negative fractions is included; long-duration-only
coverage would be insufficient. No library method, source helper, candidate,
FDD or private124 replay was executed for this audit. A Source-compatible owned
substrate and component evidence remain Level2 target requirements before wiring.
