# Release dry run and publication prerequisites

The release command builds concrete downloadable distributions for all six language packages.
It never creates a tag, release, registry entry or r-universe registration. The tag trigger and
manual workflow both run the same no-publish path; a manual publication request fails before
building. These are educational reference screening rules, not commissioned controls.

```sh
uv sync --locked
uv run python -m scripts.release.assemble --out /tmp/oba-release-unique --ref review-dry-run
python -I scripts/release/verify.py /tmp/oba-release-unique/artifacts
```

Use a new output for a different source. Failed attempts remain under `work/<language>/attempt-N`
with exclusive command logs; retry the same command to retain the first failure. Completed stages
are checksum-verified at final assembly. `--reuse-bundle PATH` retains already checked
unaffected distributions only when their corpus and implementation digests are unchanged. `--packages python,rust` allows incremental preparation;
final assembly requires all six stages. Output must be outside the checkout.

For a previously verified exact package, `--reuse-python PATH` and `--reuse-rust PATH` compare
actual archive/module/card bytes and installed-receipt checksums with current source before
reusing it. Rust additionally executes the installed CLI's current catalog. These options do
not manufacture numerical evidence. `--r-image IMAGE` reuses a dependency image and records its
actual image identity; it still builds, checks and installs a new R tarball. `--axon-runtime PATH`
reuses a matching pinned image witness; Xeto and the real Fantom pod are rebuilt and executed.
The Axon fixed container names require an exclusive lease when agents share a Podman host.

Each package keeps its existing independent version; `spec/VERSION` remains independent.
`release.json` derives package/spec metadata and per-rule capabilities from actual cards and
package manifests. SQL's first independent archive version lives in `scripts/release/packages.json`.
The manifest preserves unimplemented/inexpressible capabilities; archives do not promote them.
The recorded matrix build commit can predate the source commit: exact current corpus and all
implementation digests are separately verified. The existing spec changelog is retained without
a new spec release or version change.

Before accepting a dry run:

- All touched-language quality gates pass; retain the exact CI source and first-failure logs.
- Matrix and every native runtime report match the current corpus/implementation digests.
- Python sdist produces the wheel; the noneditable install runs independent native fixtures.
- Rust core crate passes extracted tests/external fixtures; the binding crate builds against the
  extracted core with Rust 1.85 and pinned wasm-pack0.15.1. The actual browser JS/WASM executes
  independent fixtures before its archive is assembled. CLI installs with a local extracted
  core patch while unpublished, and actual installed output matches the current cards/fixtures.
- R source tarball passes `R CMD check` and installs into an isolated library; packaged cards,
  descriptions and installed-source manifest match. Existing current/previous conformance receipts
  remain separate; this artifact check does not imply native coverage beyond them.
- SQL and CDL archives contain the same-distribution contracts, cards/vectors and source needed
  by their harnesses. Unpack outside checkout and execute independent native cases there.
- Xeto zip contains actual compiled library bytes and sources/notices. Fantom pod contains actual
  compiled classes; its standalone installed execution passes independent cases.
- Each artifact has its version, spec metadata, capabilities, notices and checksum recorded.
  `conformance.json` is byte-exact with the current matrix. All six package changelogs and
  `spec/CHANGELOG.md` are present. `SHA256SUMS` rejects missing, extra or changed files.
- Upstream lock/version is recorded in the attached matrix; licenses and third-party notices are
  current for all archives. No private runtime or container image is redistributed.
- Before a public release, the portal must have same-commit public acceptance and all release
  gates must be reviewed. A local dry run does not establish that publication prerequisite.

Before any later publication, obtain explicit authorization, reserve/confirm approved names and
registry permissions, register r-universe, and configure protected release credentials. PyPI
trusted-publisher preparation uses repository `ACE-IoT-Solutions/open-building-analytics-wg`,
workflow `release.yml` and proposed environment `pypi`; configuration was not changed by this
work. A future reviewed publishing job needs that protected environment and narrowly scoped
`id-token: write`. Existing workflow permissions remain read-only. Publish `oba-rules` before
CLI/WASM dependents, then repeat their registry-backed installs without the local Cargo patch.
CRAN is a later owner decision. No namespace lookup or dry run is a reservation or publication.
Old-portal archival, private-runtime public naming/linking and maintainer outreach stay held.
