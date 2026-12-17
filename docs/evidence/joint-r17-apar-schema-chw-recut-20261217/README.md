# Joint schema / CHW recut: source-only draft

Canonical schema/notes, native snapshots, capabilities and science are unchanged.
No package, WASM or evaluator ran. Frozen13c2f15f witnesses retain exact schema
defbe0c8→d419186d and notes0881a1d8→ec494244 plus oldcc838/d216 snapshots.

`before_joint_schema` accepts only canonical390e00d3, checks raw witnesses,
reverses exactly R/Axon alternatives and the reverse guard, and demands full old
schema equality. Unknown edits stay untouched. The existing CHW3560→85e3 and
older chain remain unchanged. Raw resource checks also reject lexical edits.

The draft recut reads/verifies all933 source bytes. Only two reviewed members
change; membership,66 cases and all native math/inputs/expected stay exact.
Proposed index61da248d and contract73103ee1 change only the index hash and explicit
registered-authority-v2 version. Native gate pin updates are PLANNED, not applied.
Ten planned outputs cover both contract/index copies and six mechanical pin
replacements (P/R gates, build.rs, Hatch, Rust sync, conformance).

The writer requires explicit reviewed plan/contract/authority hashes, separately
applied canonical postimages and exact existing native preimages. It preserves
all933 old bodies in a verified archive/index BEFORE any native write, under a
new applied-v2 namespace; existing output refuses. It never writes canonical
metadata or science. The original writer/ledger remain untouched. Preparation
keeps oldv1 behavior, with a strict futurev2 reader for fixture compatibility.

First metadata9PASS; first types6 union-inference errors preserved; explicit
ledger annotation gives0 errors. Expanded12 metadata controls PASS. No positive
writer call. The original schedule-helper CHW NIM assumption is separately
repaired using exact3 qualification validation and preserved3 old bytes, full
transitive copies, unchanged SHA expectations. Five new controls and the original
failed historical test await Root source review/GO before their FIRST execution.
Root owns the actual joint apply, mirror regeneration, qualification and one
fresh WASM build. No old report restamp or PG/SDK100/primitive replay.

Root-reviewed follow-up: FIRST five CHW fixture controls plus both original
historical tests passed7/7 unchanged. The recut tests now use an explicit old
physical context restored from ten pinned raw native/source preimages, old two
resources, prototypes and preserved NIM metadata. Actual-root checks accept only
the exact old pair/all933 or future reviewed v2 pair/all933 and six mechanical
pin postimages. First expanded context12PASS/1FAIL exposed missing preserved NIM
metadata, fixed by completing that transitive fixture closure. Corrected13PASS,
types0. Future actual-v2 branch has not run before apply; no source claim says it
has. Both first outcomes and the host-Python missing-jsonschema setup are retained.

The subsequent actual update and first verification results are recorded in [APPLIED.md](APPLIED.md). The draft statements above describe the retained pre-apply checkpoint.
