# Native trace number transport clarification

This additive clarification precedes both private candidate freezes. The original
source-only packet and every independent expectation remain unchanged.

Native Python responses use standard JSON-serializable scalar values. Trace
`held_seconds` and `streak_elapsed` are finite binary64 numbers obtained by correctly
rounding the exact rational microsecond count divided by 1,000,000. An exactly
integral elapsed value may instead be represented as a JSON integer. Python callers
must not need a Decimal-aware JSON serializer. Rust numeric tokens are compared by
their correctly rounded binary64 interpretation at the common JSON boundary.

The ABI's phrase "exact elapsed-second JSON numbers" means this deterministic
projection of exact elapsed microseconds, rather than a claim that binary64 can
represent every decimal fraction. Keep clock identity, duration accumulation,
confirmation and all PostgreSQL NUMERIC summary arithmetic exact internally.
Never feed the rounded trace projection back into screening, confirmation or source
summaries. The source-summary text/null contract is unchanged, including scales.

This concerns only explanatory trace transport. It changes no input policy, source
operation order, held interval, predicate, threshold or source summary.
