# Catalog-backed variant links

Four existing Open-FDD cards were described as absent because the portal copied
old authored availability flags. The content builder now resolves card presence,
title and editorial status from the actual catalog. Registered draft cards get
internal hash links; an unregistered reference keeps its pinned upstream link
and its missing-card explanation. Editorial status is not native conformance.

The extracted RuleVariants component also exposes the existing cross-family card
links and their authored non-equivalence notes. Every physical idea, membership,
source link, difference and note remains unchanged. This fixes the existing
crosswalk presentation; it does not complete the full C9/OCL crosswalk.

Eleven metadata tests, 237 web tests, repository lint/Python types, Vue types,
scoped ESLint and formatting pass. The complete current content builder produces
the exact generated crosswalk. Three browser checks passed against a fresh Vite
build: registered-card navigation, missing-card behavior, and APAR/G36 navigation
with the original policy caveats. A subsequent test revision derives expected
presence/status from canonical cards, so later sensor admission does not make an
old absence assertion stale; all three checks passed on the same site artifact.

The scientific package's eleven files match the retained original artifact byte
for byte. No new native qualification, CPU attribution or timing acceptance is
claimed. The observed initial script gzip is 162,293 bytes. Full coupled portal
assembly still awaits the other report/native batches.

The 14,095-file site is retained in a verified external 8,761,290-byte archive,
with SHA256 and full payload count in `_generated/receipt.json`. After all owned
browser/server handles closed and a file-use check passed, its 78,806,702 bytes
of unpacked build artifacts were reclaimed. Source and browser evidence remain.
