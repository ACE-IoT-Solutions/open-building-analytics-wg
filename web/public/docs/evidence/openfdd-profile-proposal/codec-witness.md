# Pre-probe timestamp and literal-type witnesses

These hand calculations precede this agent's PostgreSQL codec/type probe. They do not create rule vectors or execute an FDD implementation. The proposed profile is PostgreSQL17 with1µs resolution; canonical G36 remains unchanged.

## Modern epoch one-microsecond boundary

Canonical UTC ISO observations are `2026-01-01T00:00:00Z`, `2026-01-01T00:00:00.000001Z`, `2026-01-01T00:00:00.000002Z`. Their admitted Unix microsecond ticks are1767225600000000,1767225600000001,1767225600000002. Source forward held ticks are[1,1,0], or source NUMERIC seconds[0.000001,0.000001,0]. A source streak with raw true throughout and an effective source confirmation threshold0.000001s has totals[0.000001,0.000002,0.000002], so all three source confirmation labels are true; the last holds zero time. Unsuppressed fault/covered/active totals are exactly2µs before hours conversion, assuming source masks pass.

The epoch is between2^30 and2^31 seconds, where binary64 spacing is2^-22 seconds. One microsecond is4.194304 such steps. The binary64 epoch coordinate for the next microsecond therefore lies four steps after the first: subtracting the two epoch f64 values yields2^-20=0.00000095367431640625s, not source1µs. Comparing that incorrectly subtracted delta against1µs would miss the first confirmation boundary. Source-profile temporal calculations use the admitted integer ticks, not that subtraction.

A typed f64 coordinate one2^-22 step after the first epoch is not a microsecond-admitted coordinate. Reconstruct its nearest integerµs tick and convert back: it reconstructs the original epoch rather than that input, so it must reject. A typed coordinate produced from the legitimate first-microsecond tick must reconstruct the exact same tick and f64 coordinate and can pass. Both directions of the tick round trip matter.

## Lexical fractional tail before parsing

Reject `2026-01-01T00:00:00.0000001Z` and `...00.000000001Z` before any datetime parser: their nonzero fractional tail after six places would otherwise be rounded/truncated. Reject `...00.000001001Z` for the same reason. Accept `...00.000001000Z` as exactly1µs only after checking that every excess fractional digit is zero. Require complete UTC ISO syntax and check the original tail; inspecting an already truncated parser result is insufficient. Preserve the original token as provenance.

An explicit canonical comma-decimal ISO token, if admitted by the input grammar, must undergo the same original-tail test and be serialized to an unambiguous dot-decimal UTC wire form; do not let a parser silently weaken the check. No timezone is inferred. Finer/unrepresentable wire coordinates fail closed; no rounding or clipping is allowed by this profile.

## Source literal type boundary

The pinned formatter emits `str(int(value))` when the f64 is integral, otherwise `repr(float(value))`. Thus3.0/4.0 become bare SQL tokens3/4, while0.1/0.2 become decimal tokens0.1/0.2. Type resolution is not uniformly f64 or uniformly NUMERIC: integer-only SQRT arguments may select the float8 overload, decimal-only parameter arithmetic can stay NUMERIC, and sensor float8 operands induce float8 coercions.

Verify EXTRACT(EPOCH FROM interval), held CASE, SUM and division result types and decimal scale on the actual pinnedPG17 server. Preserve rendered literal text and its resolved type in the source-number boundary. No native sqrt/sum strategy is frozen merely by the f64 wire-input adapter.
