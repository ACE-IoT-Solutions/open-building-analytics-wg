# Static binding witness correction

The first source checkpoint at `f2dcdb3d` incorrectly described Python as
aggregating profile/condition/group errors with later schema issues. Root's
read of the actual entrypoint shows early returns in both Python and Rust.
The later Python duplicate `BindingCheck` branches are unreachable for those
mismatches; reading those branches alone did not establish actual precedence.
The original checkpoint prose is preserved in Git and the generated first-copy
record. The full source hashes remain valid; the corrected locators and finding
are recorded in `_generated/static-source-witness-correction.json`.

Root's separate normative decision remains escaped-pointer ordering within the
static binding category. The R draft already follows that decision. Both existing
ports still require frozen combined-defect controls and correction before R
qualification. This correction changes documentation only: no native function,
source authority, expected body, execution result or conformance report changed.
