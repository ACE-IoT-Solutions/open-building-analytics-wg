# Later known-selector proof-unit controls

The two literal controls were frozen in 866e9a3b before either evaluator probe.
They form a distinct epoch after the original fourteen static-priority controls.
Python first passed both. Rust first passed status-any but assigned mean-speed's
wrong-unit refusal to `/binding/proof/kind`, instead of the frozen
`/binding/proof/cohort/unit`. Complete first envelopes and logs are preserved.

The Rust schema validator now selects a known discriminator branch only when
all branches resolve through local references to distinct string `kind.const`
values. It validates the original selected branch and then continues validating
outer oneOf-schema siblings. Unknown, missing, non-string, ambiguous and
unresolved discriminators retain the previous fallback. Four direct tests cover
this boundary, references and outer required/additional-property validation.

All 43 scoped Rust AIRCx unit/control tests passed, including original fourteen
and later two controls. Rust 1.85 all-target clippy with warnings denied passed;
scoped Python Ruff, format and Pyrefly passed. The initial fmt check reported
formatting only; rustfmt corrected it before the scoped tests. Python native
source is unchanged and its two first successes were retained without replay.
No full 454-case regression has been run at this checkpoint: Root source review
precedes that Rust scope. There is no numerical, capability or report change.

`_generated/manifest.json` pins the retained complete bodies, logs and receipt.
These are regression controls for administrative error selection; they establish
no broader malformed-request parity claim.
