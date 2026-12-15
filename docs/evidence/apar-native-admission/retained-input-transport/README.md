# Retained APAR input transport

After the first immutable-input optimization, CI still observed occasional
APAR worker tails above 5 ms despite 2.2–2.6 ms medians. These measurements are
preserved. Repeated whole-input message copying was a transport hypothesis,
not a measured attribution to a particular garbage collector event.

`Engine.run` now admits an immutable input once and sends a session-scoped token
with current rule, parameters and binding for unchanged input. Every request
still invokes the full native batch. Exact copied snapshots cover containers,
all numeric values including signed zero, column names, equipment identities
and original UTC text. Changed data takes full admission again.

Tokens are issued only after successful full evaluation and invalidated before
new full attempts. Stale tokens permit one full retry using captured input and
arguments. Generation and disposal guards prevent late acknowledgments from
replacing newer data or restoring a closed session. Source/canonical full-input
transport and the public full APAR worker request remain available.

The benchmark uses the actual product protocol: the first of five existing
warmups registers the same 2,000-row input, followed by 29 retained requests.
All 30 calls execute the native kernel and return complete outputs. All 28
rules, 25 timed measurements and the strict 5 ms p95 threshold remain unchanged.
The measured boundary is worker round-trip time; main-thread snapshot comparison
is covered separately by actual UI tests.

Local verification passed all 13 focused browser checks, all 351 APAR five-field
comparisons, all 15 transport controls and all 48 Node checks. Maximum worker p95
was 2.0 ms; complete chart p95 values were 2.4/2.5 ms with 3,998 segments. Real
worker checks cover fresh parameters, invalid full attempts, stale/foreign tokens
and unavailable-rule priority. Exact-head CI remains a separate gate.
