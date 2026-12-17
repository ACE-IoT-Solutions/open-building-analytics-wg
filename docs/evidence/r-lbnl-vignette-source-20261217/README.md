# R3.2 LBNL vignette source checkpoint

This is a source/data-only epoch after the separate R12 qualification (`eb509fa0`,
shipping native source `64284f4a`). No R function, native kernel, card, schema,
canonical vector, expected value or export changes. No R/package/vignette/FDD
execution has occurred for this checkpoint.

`packages/r/vignettes/lbnl-command-position.Rhtml` uses the knitr Rhtml engine and
base graphics. It reads only packaged assets, verifies their hashes before use,
preserves the unqualified source clock and plots its existing elapsed axis.
Command, recorded position, fan status and temperature/target remain distinct.
It explicitly stops the observational assessment path: UTC, qualified operating
state and actual served-group mode-change evidence are unavailable. There is no
native LBNL call, fabricated UTC/state, fault band, detector-derived label or
claimed wider matching-condition field closure.

A clearly separate original `g36.mzvav.fc13/fault` hand vector demonstrates the
public native R API and compares all original raw/confirmed/summary assertions.
Its authored UTC/state/history facts are never transferred to LBNL observations.
Neither its existing expected file nor the curated observations are rewritten.
The four existing derivative/raw CSV assets, manifest and README are byte-exact copies
of the existing pinned portal bundle. The native example's three original files
are byte-exact copies. Attribution, source-member hashes, crop/conversion changes
and the inventory DOI discrepancy remain explicit. Simulation is not field data.

The only package metadata changes add knitr as a suggested vignette builder and
extend the packaged notice for CC BY4.0 observational data. No dependencies are
installed or upgraded. knitr engine/device availability is a future actual-build
obligation, not inferred from source alone. No rmarkdown/ggplot2 dependency is added.

The existing source-manifest intentionally still describes the qualified R12
artifact: DESCRIPTION changed in this new source-only epoch. After source review,
regenerate it mechanically and require exactly the same544 function names/bodies
and unchanged native source/card bytes. Preserve all R12 artifacts/proofs unchanged.

Proposed next verification, not executed:

1. Static R chunk parsing and scoped style/lint; build asset/hash/row-count checks.
2. Same cached current/previous R runtimes, ordinary owned contexts only; regenerate
   source metadata, build/install actual new TARs and render the vignette once per
   runtime. Keep first dependency/engine/render failures. No network retrieval.
3. Verify embedded assets, two240-row observational plots/units/relative axes,
   explanatory closure table, separate four-row native example/plot and exact
   original assertions. Save actual HTML/SVG, source/runtime/TAR hashes and logs.
4. R CMDcheck both actual artifacts. Native544 bodies must remain byte-identical
   to R12. Broader math reruns are not assumed necessary for a documentation/data
   epoch; Root decides any report/artifact freshness obligations after review.
5. Confirm installed vignette resources are available without a checkout; source
   links remain attribution only and do not fetch data or evaluate remotely.

Publication/r-universe/CRAN, detector performance and complete LBNL assessment
remain separate. This source checkpoint does not close them.
