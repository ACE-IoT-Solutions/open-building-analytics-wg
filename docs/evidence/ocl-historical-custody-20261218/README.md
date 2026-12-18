# OCL metadata preservation for older schedule custody

The existing OCL crosswalk commit changed the third-party notice, license manifest
and physical-idea crosswalk. The older schedule custody check still expected all
three preimages, so full card validation rejected these already-integrated changes.

This repair authenticates only the three exact transitions from commit
`7e5a3870d`. Every retained beforeimage matches both that commit's parent and the
original schedule protected hash; every afterimage matches the commit and current
file. The pinned index and six complete witnesses are checked before granting an
exception. Original hashes, witness content and other paths remain protected;
there is no general exemption for license, documentation or crosswalk files.
Isolated historical fixtures copy the complete authenticated closure.

The [independent source/data review](peer-review.md) confirms those identities.
Twenty-three new controls cover the exact transitions, wrong original hashes,
current/witness/index mutations, missing files, aliases and unknown paths, plus
actual schedule custody. The combined 148 metadata/history tests pass, as does
full validation of all 121 cards and vector fixtures. The initial twelve errors
are retained in the generated evidence. Ruff lint/format and explicit Python
3.13 type checks pass. No canonical file or scientific implementation changed.
