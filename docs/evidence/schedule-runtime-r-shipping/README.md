# Actual R shipping check for the 116-card schedule admission

Starting from `2950b076`, the existing container workflow ran against actual pinned
R 4.6.2 and R 4.5.3 runtimes. Both ran 583 package assertions with no failures,
warnings or skips, passed lint and installed-provenance checks, passed all 1,418
native R conformance cases, and completed `R CMD check` with `Status: OK`.
The four schedule cards remain unavailable in R; the 31 existing native R rules
are unchanged. These are educational reference screening rules, not commissioned controls.

Both containers independently synchronized all 116 card copies. Their copied cards,
source manifests and complete observed outputs are byte-identical. Result records
match except for their actual runtime version strings. The prior 112 card copies
remain unchanged. All 274 refreshed manifest entries match their source bytes.
The actual R corpus digest also matches the independently computed Python R digest:
`1d3c3a052f3370d4d43aaf5e65b90453b07460f8552c58591ce27a68f7fb0fbe`.
The isolated contexts contain the pinned schedule source authority; the existing
workflow verifies context digest equality before executing package checks.

The first current-runtime attempt is retained: 573 assertions passed and two failed
because the catalog test still expected 112 entries and omitted the four unavailable
schedule IDs. The authorized correction updates only those catalog expectations and
checks the four R refusals. No runtime arithmetic, capability or schema changed.
Later quiet windows paused and resumed the same container processes; no functional
checks were restarted to obtain a different result. An early artifact watcher expired
during those delays; the replacement captured both actual shipping packages.

Lossless [receipts.tar.gz](receipts.tar.gz) contains first-error logs, both complete
successful workflows, actual package tarballs, container image metadata, dependency
versions, all copied cards, manifests, complete observed outputs and result records.
The package payloads differ only in DESCRIPTION packaging metadata; both actual
package tarball hashes and the precise member comparison are recorded inside.
Archive SHA256: `7250775a6c5e39a1e7e52a11bfb0b812d991015d29adfb4e734ac4d5b0cefb44`.

Actual observed-output SHA256:
`2190a88ed85983a720cb8a6357a8e161fea31c5ca21b2a9ffcc2450e9b544cb7`.
Actual source-manifest SHA256:
`754f9cb299e1bbecee7828a7b72b7e2b21b5738ed6fa292f8f11be0165711631`.

No global report or matrix was changed. Reports in the archive describe this isolated
R tree and require the usual final-tree provenance checks before broader publication.
