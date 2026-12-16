# Shared averaging scratch and direct typed capture

Source c6658048 combines one request-local averaging scratch buffer with direct
cut-zero capture into the existing typed mean columns. The bank's interval state,
expiry, hold logic and every floating-point expression/traversal remain unchanged.
The wrapper clears logical scratch entries before and after every normal return.
One buffer serves all banks sequentially; its capacity retains the largest single
mean overlap encountered until the fold ends. This is a lifetime tradeoff, not
a universal constant-memory or speed claim. A per-bank draft was never compiled
or evaluated and remains preserved as an unexecuted prototype.

Direct capture removes only the temporary map and later drain. All values,
diagnostics and predicate inputs are still computed at every real control cut.
Only the original first cut appends each observation mean. Independent source
review verifies the exact canonical arithmetic, fixed key ordering, private final
capture and unchanged admission/predicate/output modules. Allocation-failure
timing is outside scientific output equivalence.

Fresh Rust 1.85 formatting, strict Clippy and 302 workspace tests pass, including
a poisoned scratch buffer shared across two banks, partial warmup, missing data
and signed-zero controls. Global 3405 and derived-profile 253 cases pass. All
253 literal plus 24 diagnostic raw responses and 36 complete large responses
match their original pinned bytes, including 100,000-row histories and real cuts.
Expected values, original source packets and earlier failed timing runs remain
unchanged. Independent review checks saved bodies and the actual external
consumer source/dependency/build/binary chain without replaying kernels.

The archive retains source, actual used CLI/consumer, complete large bodies,
reports, original logs, intermediate scratch-only checks and both source/native
peer reviews. All 75 members were reread against the manifest. The final compound
native attempt has no failures. WASM, browser, installed artifacts and timing
qualification remain separate and pending. This is educational screening logic,
not commissioned control logic.
