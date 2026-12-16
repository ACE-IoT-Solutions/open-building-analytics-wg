# Explicit SZVAV profile admission checkpoint

This batch makes the fourteen derived-state SZVAV reference implementations
available through the explicitly named Python and Rust profile APIs. The global
card contracts remain unavailable: their original 363 condition witnesses and
155 shared operational witnesses have not been replaced or satisfied by this
profile. This is educational screening logic, not commissioned controls.

## Custody and scope

The original fourteen cards are retained byte for byte in
[_generated/preimages](./_generated/preimages/). Their hashes match the unchanged
schedule protection inventory. `scripts/unitary_profile_custody.py` admits only
revision increments and the exact two language capability records. Profile records
use compact generated JSON formatting to keep authored cards below 500 lines.
Mutations to scientific fields, extra capability fields and original preimages
are rejected. The optional schema extension is projected only at its exact
reviewed hash, with the complete historical schema hash checked afterward.

Native scientific bodies are unchanged. Two equivalent Rust expressions were
simplified to satisfy strict Rust 1.85 Clippy without lint allowances. Runtime
gates check canonical IDs and capabilities before request evaluation; independent
review additionally identified and corrected aggregate failure handling for
inconsistent declared capabilities.

## Recorded validation and remaining gates

The [receipt inventory](./_generated/receipts/manifest.json) retains original
failures alongside corrections. Public Python and Rust profile checks each passed
253 frozen cases. Full Python validation initially recorded 6,332 passes, five
skips and a historical-schema guard failure. The exact schema projection corrected
that guard; focused regression checks passed. The corrected matrix/helper tests passed 57
checks; all maintained Python types, lint and formatting passed. Rust core/CLI tests and strict
Rust 1.85 Clippy passed. No failed receipt is replaced by a later success.

This source checkpoint is not final admission evidence. Installed Python and
extracted Rust package recuts, independent gate review, 36 large-history native
replays, refreshed global and profile reports, and browser/public acceptance
remain separate checks. Reports from earlier trees are stale and are not
relabeled by editing their digests. These checks do not establish complete
Guideline 36 source verification.
