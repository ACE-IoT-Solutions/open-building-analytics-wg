# Request-local SZVAV input-map experiment

Source cb20c0ce moves only the predicate input-map construction from each control
cut to before the observation loop. Parameters and symbolic keys are fixed for
each admitted request. Every dynamic mean/current/transition/fraction value is
still overwritten, including unknown values, before the predicate reads it.
Independent review inventories all fourteen pinned definitions and finds no key
collisions or stale-value path. Arithmetic, iteration, admission and output are
unchanged; this is an isolated experiment with no performance claim.

Fresh Rust 1.85 formatting, strict Clippy and 301 workspace tests pass. Global
3405 and separate derived-profile 253 conformance cases pass. An external Rust
consumer preserves each original request as raw text and matches all 253 literal
and 24 diagnostic native responses byte for byte. All 36 complete large responses,
including 100,000 observations and real control cuts, match the pinned original
0381 bytes. Expected values and original source/oracle packets remain unchanged.

The first profile attempt lacked a system-Python dependency before evaluation.
The first byte-check driver incorrectly passed pretty JSON to the CLI JSONL
transport; its shape errors and raw mismatch remain preserved. The corrected
consumer carries the exact original request string in an outer JSONL record,
without changing the candidate or expectations. Independent review checks that
consumer source, dependency path, used binary and saved comparison evidence;
it does not replay kernels or timing.

The archive retains all first failures, actual used CLI/consumer, source, both
peer reviews, complete large bodies, reports and logs. Every member was reread
against the inventory. WASM, browser, installation and timing qualification remain
pending; the earlier nine worker timing failures remain failures. This is
educational screening logic, not commissioned control logic.
