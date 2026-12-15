# Complete artifact reuse guard correction

The original F7 commits, 23-file bundle, artifacts and first receipts remain unchanged.
The earlier raw Python check omitted runtime JSON, data/license bytes and generated metadata.
The corrected guard builds a current-source sdist, then its wheel, without installing or
rerunning numerical fixtures. Every wheel member is byte-compared, including runtime data,
licenses, METADATA, entry points and RECORD; every authoritative sdist member is compared too.
Only CHANGELOG.md, the release narrative, is excluded from sdist comparison. Any effect of that
file on a build remains covered by the resulting complete wheel/metadata comparison.
The bundle-reuse path runs the same proof instead of relying on a Python implementation digest
that does not enumerate every runtime JSON file.

The unchanged actual Python artifacts pass the complete guard. [Acceptance](acceptance.json)
records exact original artifact hashes and compared member counts. The compressed complete proof
retains every compared source/archive member checksum and fresh reference artifact hashes.
Actual sdist→wheel logs are retained; no2,737-case rerun or artifact replacement was needed.

Raw Rust reuse now requires Cargo.toml.orig, validates normalized package fields against resolved
workspace metadata, compares dependency declarations and target entry points, and validates lock
versions/checksums/sources against the current workspace lock. A package may have a smaller
feature-dependent dependency-edge set than the whole workspace; foreign edges and unresolved
dependencies are rejected. Optional Cargo VCS metadata is shape/path checked and remains
informational, never substituted for full source equivalence. All three actual Rust archives pass.

Nineteen release tests pass. Adversarial controls perform real builds after changing only JSON,
package description metadata, license text or a newly added data file, while module/card bytes
stay fixed; each old artifact is rejected. Further Rust controls change only inherited workspace
version/license, generated dependencies/target/extra fields or lock checksums and require rejection.
Existing missing-source and artifact corruption controls remain active. No runtime, rule, vector,
version, capability, scientific source or spec change occurred.
