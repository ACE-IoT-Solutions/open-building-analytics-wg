# Rust completed-window integration

This isolated branch starts at Source87 commit `1d9cfa3f`. It adds the reviewed C6
implementation and explicit core, CLI and WASM APIs. It changes no cards,
capabilities, role registry or generated catalog. All 65 prior native definitions
remain available. These are educational screening references, not commissioned
controls or code-compliance determinations.

## Native contract and entrypoints

`oba_rules::aircx::evaluate_condition(id, frame, parameters, aircx_binding)` returns
`Result<AircxOutput, AircxError>`. The output has exactly ten typed outer fields.
Nested tagged records preserve the reviewed completed-output JSON vocabulary,
wireHex text and decimal microtick strings. There is no `RuleOutput`,
raw/confirmed series or fault-duration projection. This API is batch-only.

Availability precedes caller data. A known C6 identity without native card metadata
returns `not_implemented`; an arbitrary unknown identity returns `unknown_rule`.
Once admitted, frozen binding, parameter and whole-input validation retain their
order and minimal error envelopes. Generic alarm APIs refuse C6 and direct callers
to the separate interface.

`oba-cli aircx --rule ID --request request.json` reads one request envelope with
`aircx_binding`, `parameters` and `frame`. Availability is checked before opening
the file. One envelope avoids changing binding/parameter/input error precedence
through separate file decoding. `conformance` has a separate C6 literal/RLE branch
and exact completed-output comparison; the old 65-rule lane remains intact.

WASM exports `preflight_aircx` and `run_aircx`. The latter accepts a JSON **string**
and returns a JSON string. Caller objects are rejected after availability. This
avoids arbitrary-precision serde token objects, microtick rounding, numeric string
arrays or JavaScript condition arithmetic. It does not add a frontend execution
path; C6 teaching pages remain read-only until a separately reviewed admission.

## Preserved implementation and package boundary

The independently peer-cleared Rust source is commit `6fdf3eed`, manifest
`9f3e5c3a`. Thirteen native files have only mechanically verified namespace,
internal visibility, test-wrapper and rustfmt adaptations. Six packaged JSON files
are byte exact. No predicate, arithmetic or collector was rewritten.

The fixed timezone dependencies are `tz-rs = 0.7.0` and `jiff-tzdb = 0.1.4`, supplying
IANA 2025b without host timezone files. The integration retains the existing
workspace chrono version. Runtime reads only conditions, binding schema and
default JSON. Their exact paths, the two optional Python runtime JSON paths and
the shared literal decoder are now conditionally included in source digests.
Control JSON and the unused archived input schema remain excluded from runtime
JSON selection. Three focused mutation tests cover these distinctions.

## Actual proof and limits

The real 87-card catalog still refuses all 17 C6 definitions. A separately labeled
104-card validation copy adds only temporary Rust implementation objects to the
reviewed C6 cards; all 87 earlier bundled card objects remain unchanged. No such
status change is an adoption input from this branch.

All 454 frozen cases pass through a standalone packaged core consumer, an actual
Rust 1.85 installed CLI and release-compiled WASM. Comparison checks exact keys,
scalar types, binary64 bits, wireHex and microticks. Normal conformance passes
454 C6 cases and 2,382 combined cases in that temporary catalog. The real catalog
passes its unchanged 1,928 cases. Both source-digest implementations agree.

Actual workspace tests pass 130 checks; the unpacked core passes 31 library tests.
Stable Clippy, formatting and explicit Rust 1.85 compilation/tests/WASM checks pass.
Forty-five compiled/configuration controls cover unavailable-first behavior,
untouched proxy requests, malformed bindings, mixed textual equipment labels and
submicrosecond refusal. The shared Root comparator separately agrees with all
454 observed core results.

Direct CLI registry packaging still requires the unpublished `oba-rules` version.
The refusal is preserved. An actual isolated CLI install with an explicitly labeled
extracted-core patch succeeds, without registry publication. Core `cargo package`
and its extracted tests pass normally. An early staging-script version substitution
and the unavailable-registry attempts remain disclosed setup failures, not successful
artifact proofs. Rust 1.85 Clippy also reports two inherited lints in unchanged
Source/classifier code; stable Clippy is clean, and those implementations were not
edited to satisfy an older lint set.

No browser, timing, deployment, registry publication or C6 capability promotion is
claimed. The six foreign-language reports are not refreshed here. Root owns final
metadata composition, independent integration review, report refresh and admission.
