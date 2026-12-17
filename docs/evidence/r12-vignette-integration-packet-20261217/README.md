# Exact R12 + final R3.2 source integration packet

Read-only target snapshot: Rootde09f2045d3507207a604a859e52e9a17fccc4e7 plus
its explicitly recorded dirty CW3/0.7 source packet. `root-status-before.txt` retains
that distinction. Root R source remains f51/R85. Every existing changed R file is
byte-identical to the qualified source basecdd1f938; the packet asserts that fact.
No Root file was written, no R/candidate ran, and no Git worktree was created.

`packet.json` closes79 proposed source paths with exact before/afterSHA+mode.
`before/` retains every existing preimage; `after/` contains only source additions/
updates. This is a review packet, not an auto-applying installer. Reject any changed
beforeimage before copying; do not overwrite concurrent Root work. No spec, roles,
canonical card, packaged-card mirror or capability status is in source/after.
The protected ledger pins all501 current spec/card files including121 cards.
Root's0.7 schema/roles/CW3 additions stay byte-exact and are never replaced by an
old primary copy. Docs are separate exact copies with before/after states; preserve
any Root-only additions and HOLD existing different documents.

Source includes qualified handwritten ECON6/schedule4/RESET/TRIM, their native APIs,
per-rule teaching paths, native source metadata, original595 data-only comparison
snapshot/helper, tests and R producer wiring; final Rhtml/data-only vignette and
its9 exact assets; NAMESPACE/help pages and only required DESCRIPTION/NOTICE changes.
Native shipping R12 is64284f4a; vignette341c259a changes no544 native body.
Original archives040c/48c remain unchanged and external, with bounded docs/receipts.

Two shared files need only the displayed patches, preserving every other Root byte:
`conformance/provenance.py` adds R ECON/schedule metadata and literal snapshot to
R collection; `scripts/check_file_length.py` exempts ONLY the already trusted,
digest-checked generated R ECON registry. No authored R exemption is added.
The shared provenance file itself is pinned by report digests, so final source
integration/Root0.7 admission requires genuinely fresh reports as Root coordinates;
this packet never restamps them or reuses the private97 report as currentRoot.

## Target-only generated outputs and test compatibility

DO NOT copy the qualified `inst/source-manifest.json` reference into Root.
`reference/qualified-source-manifest.json` provides the544 exact function names/
bodies for comparison only. Root now has121 canonical cards; packaged R cards
must be synced from CURRENT Root, then the real R source-manifest generator run
against that target. This binds current0.7/CW3 metadata, not stale118 mirrors:

```
Rscript packages/r/tools/sync-cards.R ROOT
Rscript -e 'source("packages/r/R/provenance.R"); m <- .oba_source_manifest(ROOT); jsonlite::write_json(m, "packages/r/inst/source-manifest.json", auto_unbox=TRUE, pretty=TRUE)'
```

Replace ROOT with an explicit R string/root argument in the actual owned launcher;
these are descriptive generator entrypoints, not executed commands in this packet.
Confirm all544 native bodies and NAMESPACE equal the qualified reference. Revalidate
all current cards normally. New CW3 R global/scoped capabilities remain NIM.

The proposed `test-catalog.R` is the reviewed R12 test plus a **separate unexecuted
TEST-only compatibility projection**: exact121 catalog, exact3 CW3 IDs0.7, their
fixed global/scoped R NIM/null records and generic preaccess poison assertions.
Native count remains85 before R12 admission,97 afterward. No flexible count/tolerance
or source/card/domain narrowing is introduced. Root should source-review and run
these mock/metadata tests after materialization. No test here supplies new science.

The frozen595 sourceFiles audit matches the current Root snapshot except the one
new data-only helper, which is included in this packet. The original snapshot,
expected bytes and source archives are unchanged; no authority recut is proposed.

## Separate12-card promotion proposal, not applied

`R12-PROMOTION-PROPOSAL-ONLY.json` lists exact current card preimages, old R records,
proposed implemented/per-ID paths/educational qualification notes, and unchanged
expressibletrue/reasonnull. It is NOT in source/after. Root owns schema/semantic/
historical custody guards, lexical R-block-only card edits, notes/revisions,
packaged-card sync, final actual default artifact/report refresh and promotion.
Keep review/source/legal state unchanged. Private97 proof040c qualifies known
science; it is not currentRoot metadata admission. All twelve teaching paths are
actual reviewed handwritten per-rule R files, not shared Python/R orchestration.

After source review, Root can apply exact source whitelist, regenerate current
metadata, perform agreed installed/default qualification and fresh normal reports.
Original950+3405 dual-runtime source proof and docs-only48c remain separate epochs.
Do not infer CW3 R science, complete LBNL assessment, r-universe publication or
arbitrary carrier/math-domain parity from them.
