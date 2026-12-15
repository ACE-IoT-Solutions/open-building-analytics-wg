# Narrow administrative error parity overlay

Base production handoff0346759e4a6e124105a6956e33794c8dcb2462f6 remains immutable.
This separate overlay changes only economizer administrative integrity errors. It introduces
no numerical, binding, parameter, clock, weather, kernel, capability or registry change.

The new family now reports invalid_configuration for immutable-card mismatches, matching
the established C6 administrative vocabulary and Root's Python counterpart. id, family and
specVersion each retain their own /card/{field} pointer. Pipeline shape/properties use
/card/pipeline; roles, parameters and logic retain their existing corresponding pointers.
Ordinary availability still precedes trusted metadata and all request decoding. Foreign
implemented IDs return unknown_rule /ruleId after ordinary availability; known unavailable
IDs retain not_implemented /ruleId. Candidate scientific error codes and Source6's separate
invalid_card behavior are unchanged. Administrative errors carry no SQLSTATE or result arrays.

The literal cross-language expected-code/path table is admin-error-contract.json. Runtime
code changes only check_identity in the new economizer module; tests strengthen exact
code/path/no-SQLSTATE expectations and foreign-ID order. The maintained external F7
consumer adds matching public foreign-ID assertions. Existing F7 mathematical expectations
and all355/2737 numerical fixtures are unchanged.

First discrepancy was reproduced before correcting runtime code: the new id-pointer test
observed (invalid_card,/card/pipeline) instead of (invalid_configuration,/card/id).
The complete first failure and both source preimages are preserved under _generated.
No first failure, expected result or frozen parent artifact was replaced.

Focused actual checks use explicit Rust1.85.0 rustc/rustdoc and toolchain PATH:

- Eight focused economizer tests pass, including78 scalar/structural integrity mutations
  across all six IDs, configuration priority and foreign-implemented/unavailable/unknown IDs.
- All four existing Source6 public tests pass; its source remains byte-identical.
- Focused final administrative tests, cargo fmt and Clippy pass. Clippy retains the same
  two untouched-baseline allowances as the parent (precedence/nonminimal_bool).
- The maintained F7 consumer compiles and its guard-only request executes successfully;
  no full2737 or355 mathematical replay was needed for administrative strings.
- Actual release WASM:90 negative requests against a private diagnostic compiled catalog
  with six distinct metadata-field corruptions pass. Both run_economizer and
  preflight_economizer return the literal administrative code/path before malformed JSON,
  nonstrings or Proxy access. Getter count is zero; no SQLSTATE appears.
- Actual all-NIM release WASM:90 availability/foreign-ID/unknown-ID requests pass with zero
  Proxy getter touches. Main cards/caps are unchanged. The diagnostic catalog exists only
  outside this worktree, is hash-frozen before execution, and is not capability authority.

Package scientific replay and fresh independent admission review remain Root's final
composition gates. This administrative overlay does not promote or publish capabilities.
Educational reference screening is not commissioned controls or proof of healthy equipment.
