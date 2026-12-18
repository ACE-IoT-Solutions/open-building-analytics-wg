# CDL minimum Rust toolchain check

The maintained CDL package passed a fresh offline, locked `cargo +1.85.0 check
--all-targets` using its declared minimum Rust release. The private target was
empty before this single invocation. No conformance case or graph was replayed,
and the current ordinary report continues to identify its actual Rust 1.99
executor. This is compile/type-check evidence, not a replacement runtime report.

All 30 selected Rust, Cargo and embedded fixture inputs equal the committed source
at `7775bb3c`. The copied dependency registry remained byte-exact to its idle
original (2,315 files); the command wrote only its private cache/target. The build
script's compiler string and Cargo rustc-info file confirm actual Rust 1.85.0.

The initial metadata observer failed on a relative/absolute path mismatch before
saving its ledger. The shell then continued to the single successful check.
Compiler/source hashes were collected afterwards and are explicitly labelled as
such; no before-hash claim or second compile is made. The command log and bounded
receipt are in [_generated/check-first.log](_generated/check-first.log) and
[_generated/receipt.json](_generated/receipt.json). The full copied-registry ledger
and target remain external at `/tmp/oba-cdl-msrv-1.85-20261217`.

These rules are educational reference screening logic, not commissioned controls.
