# Zone matrix adapter verification

The direct Zone consumer returns language cells directly beneath the profile id.
The shared matrix expects a `languages` object and uses `verified` for passing
vector evidence. A Zone-only dispatch adapter now supplies manifest-derived
metadata, copies the cells and maps only `passing` to `verified`.

The direct API, all foreign dispatch branches, default unavailable capability and
named implemented card state remain unchanged. The independent source review
confirms the foreign AST inverse. The actual evaluated artifact remains the
historical d8edafca source / 30855 wheel; this adapter does not evaluate a new artifact.

Six metadata checks passed: Ruff, formatting, maintained Python types (zero errors,
12 baseline ignored), 16 focused matrix tests, file lengths and diff validation.
The two new tests exercise real saved admission under an SDK import veto, both
with and without the report, followed by the shared CLI failure collector. Foreign
runtime execution and digest generation are isolated in these tests.

The [copy index](_generated/COPY-INDEX.json) retains exact source snapshots, source
review, frozen commands and complete raw check outputs in deterministic gzip
objects. No conformance report was manufactured by this check. A future report
projection must bind the corrected clean source commit and current digest.
