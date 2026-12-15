# VPACC R catalogue acceptance, 2026-12-15

This metadata-only refresh copies the three canonical VPACC cards into the R package
and regenerates its source/card/helper manifest using actual pinned R 4.6.2. The cards
now describe the admitted Python and Rust implementations. Their R availability remains
not_implemented; no native R kernel or capability is added. The native function manifest
is unchanged. The only seven changed file fingerprints are the three canonical cards,
three packaged card copies and Root's updated conformance/digest.R helper.

Both cached Linux arm64 environments were reused without dependency downloads:

| R | Derived dependency-image ID | Pinned runtime base |
| --- | --- | --- |
| 4.6.2 | 4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e | c9ae06cf15a31232b4e24c367d080d3ec192875f27bae83d31c7c011266eacec |
| 4.5.3 | 64fd5d52dc6e1c66c614ba0feef73463c99667bfa6c28b6fe270807a719a5486 | 3ecfbcb649ffbc6bd1eba67dff2ac873b844d55a624162b546fb8857b070377d |

Each capped container used two CPUs, 3 GiB, no network and copied source files rather
than host mounts. No host Rscript was used. Actual current R ran sync-cards.R once
before builds; previous R checked those exact synchronized files without regenerating
them. The selected snapshot includes the current full Python provenance helper, matching
R digest helper, conformance/vpacc.py and both rich hand-authority JSON directories.

Each runtime passed all of the following:

- 565 test assertions with zero failures, warnings or skips, plus no lint findings.
- Source-tarball build and clean R CMD check with Status: OK.
- Source-tarball installation into /external-lib, run from /outside.
- 110 installed metadata cards, all three VPACC card bytes identical to canonical source,
  unchanged R unavailability, and an exact embedded source manifest.
- Native utilities: 44 classifier cases and 25 stage fixtures.
- Eight provenance mismatches rejected, with identical-copy and startup-shadow controls.
- A fresh installed-package report passing all 1,418 native cases: 1,005 canonical and
  413 Source cases across the unchanged 31 native R rules.
- A separate capture of all 1,418 complete native outputs, followed by card/manifest drift checks.

The reports were produced outside the checkout under
/tmp/oba-vpacc-r-catalog-proof-20261215/current and previous, then copied verbatim into
_generated/. No prior installed-package report was reused as current evidence. Complete
observed outputs and source manifests are byte-identical between runtimes. Current full
observed outputs also match the prior pinned current-R baseline as regression evidence.
Both actual R corpus digests match Python:
eea27526284b1b12fb0c032ded10685a6141de56cd7062201d8a486bf923fc73.
No helper correction was needed. R maintainer metadata remains the approved Andrew Rodgers,
andrew@aceiotsolutions.com.

The initial/source snapshots, previous card/manifest bytes, reused image-build provenance,
actual image/container inspections, driver scripts and every acceptance log are preserved.
There were no acceptance-stage failures. Both owned containers were paused on Root's quiet
window request and resumed only after explicit release; no process or evidence was altered
during that hold. No browser timing claim is made here.

Only the three packaged VPACC cards, packages/r/inst/source-manifest.json and this evidence
directory are staged by this agent. Root owns the digest helper and serial shared commit.
The exported package remains educational reference screening logic, not commissioned controls.
