The first Rust1.85 compile-only library check passed at sourcea027acf90 with
the nondefault private sensor-sweeps-private feature. Cargo check --lib ran
no tests, controls, kernels or CLI. cfg(test) bodies were not typechecked.
This is partial syntax/type verification, not complete sensor implementation,
strict quality, conformance or SDK admission. All315 compiler warnings remain
explicit: chiefly uncalled draft items, plus two unused import diagnostics.
The raw log has316 warning-prefixed lines because its final summary is also
prefixed warning. No broad cargo fix was applied.

Before/after4517 repository inputs,3036 dependency source members/74 packages
and4 pinned runtime binaries had zero byte/mode/path drift. The full first
logs and immutable source/command ledgers are preserved. One earlier metadata
freezer setup error assumed the wrong rustup-shim path; it invoked no compiler
and remains separate. The corrected explicit3.13 -I -B metadata launcher used
discovered Homebrew shims and the pinned1.85 toolchain, one job and a fresh
owned target. Root independently reread all inputs/logs and confirmed exit0.

Portable proof is external, not committed:
/tmp/oba-sensor-rust-compile-first-20261218/proof.tar.gz
SHA256033ce48950abac4b6f1d076370d2dbb2c528a61965bbe09f93e977e4b557f94a,
25070260 bytes,7582 safe unique regular members including the manifest,
99838338 payload bytes. Every payload mode/size/hash and embedded manifest
was streamed independently by the sealing script. Compiler/OS toolchain is
pinned rather than fully redistributed; this is not a complete SDK runtime
reproduction claim. Root's independent receipt is copied verbatim.

The retained checkout and unique untracked CW evidence remain unchanged.
The task-owned /tmp/oba-sensor-rust-compile-target-20261218 cache is inactive
but belongs to the ongoing sensor task; shared Cargo cache is preserved.
Remaining domain/runner/API/qualification work is listed in
[COMPILE-READINESS.md](../COMPILE-READINESS.md). Root02363 or later integration
must selectively apply source edges and preserve the zero-hex/notices repairs.
