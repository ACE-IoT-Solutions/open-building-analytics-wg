# Native Rust economizer adoption

This adopts the independently handwritten, frozen six-rule Rust candidate into a distinct
`oba_rules::economizer_screening` batch API. It is educational reference screening logic,
not commissioned controls, physical qualification discovery or proof of healthy equipment.

The canonical result is exactly profileId, raw, confirmed, summary and sourceSummary.
Source NUMERIC values remain decimal strings; original JSON UTC tokens and uniquely
admitted numeric clock coordinates are retained until native decoding. No plotting or
streaming timeline is fabricated. Current-row eligible arithmetic overflow refuses the
whole batch with source_execution_error and SQLSTATE22003.

`evaluate(id, frame, params, economizer_binding, weather)` accepts JSON Values and returns
Result<Value, Failure>. `evaluate_request(id, request)` accepts the frozen JSON request
shape {ruleId,frame,params,economizerBinding,weather}. The fixed ID is selected separately.
The ordinary catalog availability guard runs before reading request fields, followed by
full immutable pipeline/roles/parameters/procedural-step identity checks. Parameter,
binding/physical qualification, history, weather and execution then follow the frozen
native order. Catalog and trusted metadata lookup are cached, without per-request table
scans or metadata copies. Caller-supplied cards cannot replace trusted definitions.

CLI: `oba-cli economizer --rule openfdd.econ-1 --request request.json`. Availability and
trusted identity are checked before opening the request file. Successful stdout is the
exact five-field JSON result. Typed native errors are JSON on stderr with nonzero exit.

WASM: `run_economizer(id, rawJsonRequest)` takes a JsValue that must be a JSON string after
availability succeeds, and returns a raw JSON string. Availability precedes even string
decoding; request getters are never traversed. This preserves numeric clocks and decimal
summary strings without a JavaScript object/number serialization round trip. Generic
run, run_source and streaming APIs direct an available economizer target to its batch API.

Source custody: original candidate HEAD593027a5936436170a994f2aaf159327cb996bc8;
freeze manifest SHA256204ad0a33a0d6527f0eeb7dee6d34afcc384bdfb3084e6f44f59c8b0b36ea42d.
Four approved Rust primitive files and six original source metadata records retain exact
bytes. Frame/kernel code changes only module namespace. Configuration changes only module
namespace, include paths and one-time metadata initialization. Source/native equations,
constants, defaults, thresholds, weather reduction, gates and accumulation are unchanged.
Trusted admission registry is a separate mechanical copy of the final metadata freeze
SHA256aa880c43bdd59515f17a74f26b1c701932d058fd52cc9eb38392e51088d738ae.
The prior9d58 registry and positive transport capture remain historical proof; the final
registry changes only six gap-wording steps to distinguish zero hold from clipping.
It preserves the corrected public percent labels without rewriting historical raw source.

The direct mathematical test fixture is confined to cfg(test); every shipped public core,
CLI and WASM entry point retains ordinary catalog availability. The earlier temporary
feature harness and its first355 capture remain historical proof artifacts only. Production
metadata/capability admission is a separate reviewed operation. Temporary positive catalog
fixtures used for transport proof are unpublished, outside the worktree, and are never
capability authority. Original source, prior104 cards, R/APAR/C6/Source math and original
354 expectations are preserved. New case355 comes from a pre-frozen full original
PostgreSQL17.12 overflow discriminator, never from candidate-generated expectations.

`preflight` and `preflight_request` share the exact native configuration prefix and stop
before history or weather-frame decoding. The WASM `preflight_economizer(id, rawJsonRequest)`
checks availability before as_string/getters and returns the raw JSON string `{}` after
validating actual params, binding/preheat/weather association and forbidden weather
presence. It creates no fake frame/row and performs no arithmetic. Frontends can call it
before CSV decoding so malformed history cannot preempt a configuration refusal.
