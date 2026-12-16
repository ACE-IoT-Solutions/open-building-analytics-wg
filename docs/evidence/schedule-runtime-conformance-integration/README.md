# Schedule/runtime source authority integration

The shared loader consumes all 525 literal request fixtures: 395 original PostgreSQL
17.12 summaries and full traces, plus 130 independent hand refusals. It does not
execute a detector to derive expectations. The first 367 traces come from the
original observation archive; the remaining 28 come from the additive original
trace archive. No previously frozen source, hand answer, policy or number token
is rewritten.

`conformance/schedule_runtime_authority.json` is a generated compact inventory of
consulted authority files, anchored by a fixed SHA256 in the loader. It includes
original request/answer bytes, corpus ledgers, original observation archives and
qualification metadata. The loader checks local literal bytes against those
ledgers and against original source/hand bytes. It preserves request number
lexemes and object order, including refused syntax. Expected responses retain
complete error envelopes. FLOAT8 values project from their stored binary64 text;
NUMERIC values project from exact decimal text to binary64. Numeric comparisons
require identical binary64 bits, including signed zero; objects, scalar kinds and
array order are exact.

The Python conformance runner calls the explicit canonical-ID public API. Rust
conformance uses the shared Python loader strictly as authority transport, then
calls the Rust canonical-ID public API. The standalone fixture consumer also
accepts literal requests as strings so invalid syntax survives JSONL transport.
Existing language dispatch remains intact. The four cards remain unavailable in
all six languages; bundled Rust and R catalogs receive unchanged NIM metadata.
These rules are educational reference screening logic, not commissioned controls.

Shared authority dependencies are copied into isolated R, AX, CDL and Rust fixture
contexts. A missing or altered authority context fails before evidence is emitted.
Digest inputs include the shared loader, inventory, every consulted authority,
Python parameter and message-policy JSON, and Rust included catalogs. Path sets
are deduplicated in Python, R and Rust before hashing, because a pinned corpus
ledger is also part of the normative specification. Generated reports and the
matrix are deliberately untouched.

Validation receipts and first failures are external at
`/tmp/oba-schedule-conformance-integration-proof-20261215`. The physical positive
fixture changes exactly status/path fields in eight implementation records
(four cards, Python and Rust; sixteen scalar fields). Its scope is focused replay
only and does not authorize production capability promotion.

Completed checks: focused Python public API 525/525; focused Rust public API
525/525; real Rust JSONL transport 525/525; existing Python and Rust conformance
2880/2880 each; 41 focused source/provenance tests and 84 dispatch/contract tests;
Ruff, Python types, Rust formatting/tests/clippy, and authored file length checks.
The first type, decoder and Rust envelope compile failures remain in the external
proof directory beside the successful correction checks. No global 9k suite was
repeated. R execution was unavailable locally; its updated manifest file digests
were checked against all referenced files. AX runtime execution requires its
prepared library/image and was not run; isolated-context fixture dependencies
were updated consistently. The existing Python regression process was paused and
resumed during the requested quiet window, without restarting it. Its loaded
provenance helper preceded final path deduplication; treat its external report as
regression evidence, not fresh publishable provenance. Root must execute reports
against the final integrated tree.
