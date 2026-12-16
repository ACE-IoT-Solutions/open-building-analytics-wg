# Private independent VPACC Rust candidate

This candidate implements the source-only adopted VPACC policy; it is private,
unadmitted educational reference screening logic, not commissioned controls or
certification. No conformance claim is made.

Only input authority: `/tmp/oba-vpacc-native-blind-contract-20261215`, whose frozen
manifest SHA256 is `783a94a40585c59304947e36b76fb2ecdf51d37ae4b84a2c69c118263378962e`.
Canonical identity clarification:
`/tmp/oba-vpacc-native-blind-contract-identity-overlay-20261215/IDENTITY.md`, SHA256
`eb7ca0e19ff458d0490b9d4f0becd16199c6b3fb5152ee11d9b009541991f2d7`.
The three canonical IDs are the registry channel strings.

`src/approved/{clock,error,rational}.rs` are verbatim approved same-language
primitive copies from that packet. `rational.rs` supports only clock conversion;
it is never used for channel arithmetic, intervals, summaries or predicates.
Source provenance is the packet's `approved-primitives/APPROVAL.md`.
All other Rust source is independently hand-written from packet prose/schema/
registry; no repository rules, vectors, expected arrays, hand authorities,
reviewer implementations, sibling candidates or held histories were inspected.
Own unit experiments use only small source-derived arithmetic and admission cases.

Library entry: `evaluate_candidate(rule_id: &str, frame: &serde_json::Value,
params: Option<&Value>, binding: &Value) -> Result<Value, Refusal>`.
The public `Refusal` exposes only code/path. JSONL binary accepts ruleId/frame/
params/vpaccBinding and emits exactly a native result or native refusal envelope.

JSONL command after build: `target/debug/oba-vpacc-private-candidate`.
Build offline with Cargo 1.85 and the pinned Rust 1.85 rustc/rustdoc, using
`CARGO_HOME=/tmp/oba-fc06-cargo-cache`. Freeze records identify exact binaries and
validation results. Source is frozen before any held-history disclosure. Any later
fix requires a separate overlay rather than modifying the frozen candidate.

Source-only admission clarification: `/tmp/oba-vpacc-native-blind-contract-admission-overlay-20261215/ADMISSION.md`, SHA256 `5c2b51b8dd7af7cafe0c88642fe2f6d68e7b859281d52ec27ca4a812087bf4f5`. This resolves columns-container first failure and serving-AHU identity shape; no held histories/outcomes were disclosed.

Semantic text clarification: `/tmp/oba-vpacc-native-blind-contract-text-overlay-20261215/TEXT.md`, SHA256 `908503f39ba5dcb66c03862f11f6e13c780ddb287301960dd6ac801e1e70d01e`. Pair descriptions for either kind and calibration provenance text must be nonblank, with original field order preserved. No held data/outcomes were disclosed.
