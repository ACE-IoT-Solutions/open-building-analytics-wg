# S223 FDD reuse comparison

2026-12-13 agent review of sibling `crates/s223-fdd/src/guideline36/{mod,types,expressions}.rs`
and `apar/catalog.rs`. Owner decision3 was confirmed by the user on2026-12-13: `oba-rules`
becomes the future home of the kernels; the S223 explorer adopts it after publication.

The sibling crate binds scalar channels through an RDF graph and exposes applicable/unknown
outcomes. Its G36 implementation includes fifteen AHU conditions, modes, rolling averages and
persistence, while APAR has its own mode-dependent rule catalog. Those are useful independent
witnesses, but graph binding is not the columnar package's public input contract.

The M1 slice keeps the packages separate and shares public-source interpretations and vectors.
No source code was copied. `oba-rules` uses handwritten native predicates with one `State::step`
fold for batch and streaming; its elapsed held-forward means, explicit gap resets, unknown outputs
and duration summaries implement `spec/semantics.md`. Existing sibling instantaneous/streaming
interfaces do not establish agreement on these batch intervals without shared vectors.

FC1 compares averaged duct pressure, current setpoint and fan speed command; a command does not
prove physical speed. FC4 counts transitions in `(t-window,t]`, requires complete history, and
must not suppress itself at each state change. The flatline rule has no sibling G36 equivalent;
it is an original normalized educational example. Startup holdoff and source-review limitations
remain explicit in the cards. Missing required values reset window history; the last sample
contributes no elapsed interval.

Owner decision3 is approved. The initial packages remain separate while this repository exercises
the native contract. No sibling dependency or cross-repository source move is made before package
publication. Later ports still require source and vector audit after M1.
