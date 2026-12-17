# Combined NIM source generation checkpoint

The retained R branch merged Root's exact clean combined source
672c3ea8eb44469d932f3fa07d8ab64f62fcdc0f without conflicts, producing ec2bd6a9.
The handwritten repaired 415-function source remains intact. Production AIRCx
cards still declare all seventeen R implementations unavailable; current combined
catalog is 118 and existing native membership remains 62.

A private copy of packages/r, rules and spec contained 15,284 files and 25,190,574
bytes. Every copied file hash was checked inside the retained pinned R4.6.2
container before generation. Actual Roxygen generated four new public Rd files;
NAMESPACE already contained the reviewed exports and did not change. Actual
sync-cards.R generation and its read-only --check passed with 118 catalog cards.
The only fifth postimage is the real generated source manifest. No R runtime
source, canonical card, schema, expected vector or numerical output changed.

The actual generated manifest lists 415 functions: 252 of the prior 257 hashes
remain exact, the five reviewed dispatch/provenance functions change and 158
functions are new. All 598 owned IANA timezone assets and every associated asset
member size/hash, condition/parameter source pin and manifest correspondence were
checked. Generation preserves the qualified OA/CHW card mirrors from combined
source. No package build/install, scientific evaluator or conformance run occurred.

See `_generated/combined-generation/receipt.json` and the complete first-generation
logs. The external context and pre-generation ledger remain at
/tmp/oba-aircx-r-combined-generation-20261217. This generation-only checkpoint
requires Root review before installed qualification. Joint R17/Axon metadata and
CHW shared-schema authority recuts remain proposed and unapplied.
