# R VPACC schema and historical custody closure

The initial integration admitted three R capabilities without updating the family-specific
schema restriction. The first Python regression run exposed five metadata failures; its
828 passing tests and the ten Rust VPACC tests did not establish schema admission.

The correction permits the exact R entrypoint `packages/r/R/vpacc-api.R`, retaining the
unavailable/null alternative. SQL, Axon and CDL retain their unavailable restrictions.
The semantic validator and generated TypeScript declaration now agree with that policy.

Canonical schema SHA-256 changes from
`5e31b43a5b9cdf7f74bebf884e8e7af8cd92227f37c85e42e5c85cffa517d965` to
`85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778`.
The custody projection recognizes only this complete reviewed postimage. Other schema
mutations remain visible to the older guards. Original inventories are unchanged.

Three raw card preimages from commit `c0f38430114d80ad85eb88279a04b824b60a981a`
are retained under `_generated/custody-preimages/`, with a fixed inventory digest.
Only the R capability block may change to the exact qualified postimage; all other raw
bytes must remain identical. Historical test fixtures peel this admission before the
previous Python/Rust VPACC admission, preserving both layers of evidence.

Validation and regression logs are retained under `_generated/schema-closure/`.
The first historical suite passed 109 tests and exposed two outdated metadata
expectations. Its corrected run passed all 111: the catalog asserts the exact
R entrypoint only for VPACC, and the OA comparison projects the exact reviewed
R schema before checking the older branches. No historical assertions were removed.
The targeted custody/metadata suite passed 432 tests, and the final new custody
suite passed 20 including non-R mutations. All 117 cards and vector fixtures
validate. Type generation/check, scoped Ruff/format, source length and the Rust
package mirror check pass. The prior ten Rust scientific tests also passed.

The previously qualified R report belongs to corpus `19fed1f4…`; this schema change
requires a fresh ordinary conformance run. That report is historical until refreshed.
No numerical R implementation, scientific vector, source witness or native unit changes.

Both fresh ordinary runtime reports now pass all 1,842 cases against corpus
`079494ce73e5ee95c142c29c8b08085ead61ce3f71c3b1d81779003732868822`.
Root independently checked exact 62-card vector membership, report schema, runtimes,
Level 2 and every pass/difference field before promoting the actual current report.
The previous `19fed1f4…` report is retained as historical evidence. See
[the fresh report qualification](SCHEMA-CLOSURE-R-REPORTS.md).
