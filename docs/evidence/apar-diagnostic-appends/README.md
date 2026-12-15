# APAR diagnostic append cost reduction

Every APAR fold previously searched a string-keyed diagnostic tree for every
output cell. The collector now resolves destinations once per fresh evaluation,
appends the same values to vectors, then constructs the same ordered public map.
For r01 this removes 26,000 tree searches per 2,000-row evaluation. The two bank
series follow the same sorted operand symbols used to initialize native state.

No numerical kernel, context classification, validation phase, binding decision,
parameter resolution, state transition, output cell or error priority changes.
The contract and immutable prepared-input implementation are untouched.

The receipt records Rust workspace tests, APAR conformance, full-output equality
for all 351 frozen cases in Rust and actual WASM, and current-parameter, binding,
caller-mutation, cadence and availability guards. Strict clippy retains its two
documented baseline failures. Allowing only those two diagnostics passes.

Raw initial native profile samples are retained as non-authoritative observations:
the baseline run overlapped compilation. They do not establish browser acceptance
or a timing speedup. No added browser cohort or further native cohort was run.
Integration must run the unchanged full browser budget gate; the original CI
failure is preserved independently by the root task.

The generated WASM artifact remains outside git. Its SHA256 and local path are in
receipt.json. The runtime proof scripts record the exact baseline and candidate
artifact paths used for full-output comparison. The baseline artifact SHA256 is
also pinned in the receipt. Generated logs and measurements are execution evidence.

Rules remain educational reference screening logic, not commissioned controls.
