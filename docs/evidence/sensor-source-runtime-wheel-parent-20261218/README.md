# Independent Source-wheel custody review

Root reread all four downloaded wheels using a separate standard-library reviewer.
The exact approved SHA256 digests and lengths matched, as did all 3,140 ZIP members
and their wheel RECORD rows. The 3,085 runtime members and 51 non-RECORD metadata
members match the qualified retained bytes. All 3,148 retained files still match
their frozen hashes, sizes and modes. This review installed or imported no wheel.

The four installation-specific RECORD differences and eight generated
INSTALLER/REQUESTED files remain explicit. The 74 ZIP-versus-retained permission
differences are preserved; whole-tree mode equality is not claimed. The original
[provenance packet](../sensor-source-runtime-wheel-provenance-20261218/README.md)
retains registry responses, installer/script lineage and the complete mode audit.
Root also checked all 73 imported generated-evidence manifest entries.

The independent [reviewer](_generated/review.py) and
[receipt](_generated/receipt.json) establish saved-artifact custody only.
Current-package runtime qualification, dependency adoption and report promotion
remain separate. The Python proposal is still bound to the exact scientific
source at commit 02363a43d; this evidence-only import changes none of those inputs.

External parent review: `/tmp/oba-source-wheel-parent-review-20261218`.
