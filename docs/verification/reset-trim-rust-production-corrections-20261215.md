# RESET/TRIM Rust production corrections

Base: `8763423a02c335158df562f793653f881044b1c9`. These are explicit production
overlays following the independent peer review under
`/tmp/oba-reset-trim-production-independent-peer-20261215`. Private candidates,
their freezes, original observations and source expectations remain unchanged.
These rules remain educational reference screening logic, not commissioned controls.

## Preserve ordinary JSON kinds at ingress

Arbitrary-precision `serde_json::Value` deserialization recognizes the literal key
`$serde_json::private::Number` as an internal number sentinel. The inherited
private Rust implementation consequently accepts an ordinary object as a numeric
parameter or role, or reports an incorrect root shape error for nested objects.
The plain-JSON source ABI already distinguishes numbers from objects; this is a
defect correction rather than a new admission policy.

Only the dedicated `reset_trim` ingress changes. It first retains raw JSON, then
recursively constructs ordinary `Value::Object` and `Value::Array` containers.
Only scalar lexemes reach the existing arbitrary-precision scalar deserializer.
Numbers retain their original parser rendering and binary64 conversion. Literal
sentinel keys therefore remain ordinary object keys. The existing container depth
budget is retained and checked against the original parser. Local key-order
sidecars, first-position/last-value duplicate semantics, alias relocation and all
other error phases are unchanged. No global serde feature, lockfile, other family
parser, Source profile or scientific arithmetic changes.

The peer's 20 ordering controls and six ordinary-kind controls are copied as
compact JSONL without changing expectations. The six include two unknown literal
keys and four known-field object/nested-object payloads. The original six-control
first outputs and frozen expectations are preserved. The local first reproduction
failed `literal-private-number-key-parameters` as `shape`, confirming the peer
finding, while all 20 ordering controls passed. A subsequent local test addition
had a format-string compilation error; that log is also retained.

The corrected focused suite passes all 70 frozen full responses, 174 independent
API/transport cases, 20 ordering cases and six sentinel cases. Additional local
controls reject object/array payloads at known parameters and all ten known roles,
verify discarded aliases stay discarded, preserve genuine numeric token rendering
and binary64 bits, and retain the original recursion boundary.

The actual production native module and actual WASM transport module were imported
by an external Rust 1.85.0 harness. Only `require_native` was substituted with
success; its source, dependency lock and all 270 raw requests/expectations are
preserved. Cached `wasm-bindgen 0.2.130` produced a Node module, which passed all
70 + 174 + 20 + 6 controls through `run_reset_trim`. This verifies actual WASM
numeric-kind guards and normal responses without advertising public capability.

Lossless gzip snapshots and raw/compressed SHA256 hashes are recorded in
`reset-trim-rust-production-corrections-20261215/preserved-manifest.json`.
These generated historical records preserve large raw logs without exceeding the
authored-source line limit. The peer's initial 70-case comparator failure and its
corrected comparison are retained; no runtime outcome or expectation was revised.

## Integration guard ordering

The first full workspace run exposed an inherited failure at the supplied base:
generic evaluation called the VPACC catalog lookup before the RESET/TRIM owned-ID
guard. Absent RESET/TRIM cards therefore returned an unknown-rule error before
their own availability check. A detached, unchanged checkout of `8763423a`
reproduced the same poisoned-input test failure. Both original logs are retained.
The separate integration correction moves the owns-only RESET/TRIM guard before
VPACC in `evaluate` and `RuleState::new`. Other IDs return immediately from that
owns-only guard, so their prior VPACC and other-family paths retain their order.
The existing poisoned-input test now requires exact equality with RESET/TRIM's
own availability refusal. Source, legacy core and WASM routes already guard
RESET/TRIM first and need no change. The full workspace suite then passed.

The package SPDX metadata correction is also tracked separately; existing exact
PostgreSQL terms remain unchanged.
