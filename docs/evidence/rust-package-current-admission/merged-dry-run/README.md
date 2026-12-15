# Merged-source publication dry run

All 12 applicable checks passed for PR41 source `c815ccb0`, merged as `f5bff25f`. A real `cargo publish -p oba-rules --dry-run --locked` against that merged tree packaged and verified the core successfully, then explicitly aborted upload. No package was published.

The unpatched CLI publication dry run refused because `oba-rules` is not yet present in the crates.io index; an unauthenticated registry lookup returned 404. This is the publication ordering prerequisite, separate from the successful extracted-core and locally patched installed-CLI proofs. The failed CLI staging archive is not accepted.

The receipt records the core archive from Cargo publish's temporary staging directory. An initial receipt assembly looked in Cargo package's ordinary output directory and stopped; the four raw logs were retained, then the staging location was verified before this receipt was written. No package rerun was needed.

No tag, release or registry publication is claimed by this checkpoint. Public portal deployment and acceptance are tracked separately.
