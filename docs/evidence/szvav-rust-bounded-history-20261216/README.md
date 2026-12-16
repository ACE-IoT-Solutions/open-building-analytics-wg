# Rust SZVAV bounded history retention

The candidate retires completed measurement intervals only when their end is at or before the existing row-left window boundary. It retains each crossing tuple and preserves chronological arithmetic, resets and every observation/control cut. Transition expiry uses the original left-open hour boundary while retaining the independent warmup baseline. Nonfinite cutoffs leave retained state unchanged. No public contract, scientific predicate, expected value, card, profile status, global matrix or Python implementation changed.

Base: `7b25a56d8b9e32035899848747500ba099913122`. The frozen old bank is byte-identical; the frozen old fold has only a test-module import adjustment and rustfmt import ordering. `source-custody.json` pins both originals and candidate bodies. The historical adoption ledger remains unchanged. The educational screening logic is not commissioned controls.

Rust1.85 verification: all36 independently reviewed full hand envelopes (18×2000 rows and18×100000 rows), all253 public native profile cases, all288 workspace tests, final four adversarial comparison tests, clippy with warnings denied, formatting and the500-line check pass. Full-envelope comparisons include keys, ordered arrays, all trace segments and binary64 bits including signed zero. Side-by-side tests retain the frozen old fold/bank and exercise expiry equality, crossing tuples, fractional/zero/huge windows, nonfinite cutoffs, missing current, reset/gap/proof behavior, maximum-scale arithmetic, dense transitions and internal mode/test cuts. Regression comparisons supplement the independently pinned hand expectations.

Exact commands (run from the isolated worktree):

```sh
cargo +1.85.0 fmt --all -- --check
CARGO_HOME=/tmp/oba-fc06-cargo-cache CARGO_TARGET_DIR=/tmp/oba-szvav-rust-retention-target-20261216 CARGO_INCREMENTAL=0 cargo +1.85.0 test --offline --workspace
CARGO_HOME=/tmp/oba-fc06-cargo-cache CARGO_TARGET_DIR=/tmp/oba-szvav-rust-retention-target-20261216 CARGO_INCREMENTAL=0 cargo +1.85.0 clippy --offline -p oba-rules -p oba-cli --all-targets -- -D warnings
CARGO_HOME=/tmp/oba-fc06-cargo-cache CARGO_TARGET_DIR=/tmp/oba-szvav-rust-retention-target-20261216 CARGO_INCREMENTAL=0 cargo +1.85.0 build --offline -p oba-cli
/tmp/oba-szvav-profile-admission-python-20261216/bin/python -m conformance.profile_runner --root /tmp/oba-szvav-rust-bounded-history-20261216 --profile oba-unitary-szvav-json-v1 --language rust --rust-cli /tmp/oba-szvav-rust-retention-proof-20261216/oba-cli --out /tmp/oba-szvav-rust-retention-proof-20261216/profile253-final.json
/tmp/oba-szvav-profile-admission-python-20261216/bin/python /tmp/oba-szvav-rust-retention-proof-20261216/rust36.py
python3 scripts/check_file_length.py
```

`receipt.json` records exact source, binary, authority and peer hashes. The separate `/tmp/oba-szvav-rust-retention-proof-20261216` artifact holds all raw request/expected/actual gzip files, the actual compiled CLI, source copies, strict comparator, report and logs. These candidate results are unpromoted.

Original attempt evidence remains separate in `/tmp/oba-szvav-large-original-attempt-20261216.tar.gz` (SHA256 `d10741915b7350273a64967293c0da7892bff081273a52f41681e15aeb69e1e8`). Original coverage is18×2000 rows per language plus one Rust100000-row envelope; the first Python and next Rust large attempts are explicitly incomplete. The original frozen-used binary remained016bc590…, although Root subsequently replaced its supplied mutable build path during report refresh. No replacement binary was used for the original receipts. See the original archive's custody clarification and preserved process records.
