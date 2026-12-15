# Completed-result integration corrections

The original Python 105593cd and Rust 262104dd production freezes remain unchanged.
Their numerical source and all 454 independent expected results are preserved.
This composition adds two narrow corrections before capability promotion.

The Python conformance decoder initially accepted only compressed input and expected
observations. The published schemas also admit literal rows, complete literal results
and direct typed refusals. Three recorded before-controls fail with KeyError. The
corrected decoder copies those literal forms without clock conversion or arithmetic.
The compressed decoder and strict ten-field comparison retain their prior behavior.
The larger generated format controls are representation-only expansions of an
already frozen hand case, with the original case/expected hashes recorded.

Both public APIs now require the exact pipeline identity and use
`invalid_configuration` at `/card/pipeline` for a metadata mismatch. The earlier
Python wrapper used an extra error code, while Rust checked only three nested values
and used a different pointer. This affects administrative metadata guards, not valid
commissioned inputs or numerical execution. Rust's unavailable control now checks
native availability even when a known card exists with unavailable capabilities.

The separate `aircx-api-error.schema.json` documents administrative availability errors
alongside the unchanged native refusal schema. Unknown and unavailable conditions
are refused before inspecting caller data. These errors do not represent fault
assessments or extend the frozen mathematical expected-result vocabulary.

All cards remain unavailable in this maintained integration composition. Positive
replays use an explicitly labeled temporary capability overlay. Production capability
promotion, current Source87 reconciliation, frontend and fresh reports remain separate
acceptance steps.
