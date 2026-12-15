# Release dry run and publication prerequisites

The assembly command builds concrete downloadable distributions for all six language packages.
It never creates a tag, release, registry entry or r-universe registration. Tag pushes and default
manual runs build without publishing. Separately gated future publication jobs are defined below;
none has been invoked by this work. These are educational reference screening rules, not
commissioned controls.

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
work. The prepared Python publishing job requires that protected environment and grants narrowly
scoped `id-token: write` only to that job. Ordinary builds remain read-only with no registry
secrets or OIDC permission. Publish `oba-rules` before
CLI/WASM dependents, then repeat their registry-backed installs without the local Cargo patch.
CRAN is a later owner decision. No namespace lookup or dry run is a reservation or publication.
Old-portal archival, private-runtime public naming/linking and maintainer outreach stay held.

## Prepared publication jobs (not executed)

The [workflow](../.github/workflows/release.yml) now contains actual PyPI trusted-publisher,
crates.io, R-universe registry and GitHub release attachment steps. They require a manual run
on an existing `v*` tag with `publish=true`, successful six-package dry-run verification, this
repository identity, and explicit repository variables `OBA_ENABLE_PUBLICATION=true` and
`OBA_PUBLICATION_PREREQUISITES_CONFIRMED=true`. `OBA_PORTAL_ACCEPTED_COMMIT` must equal the
exact tagged source commit. Leaving these unset keeps publishing disabled.

The source commit must match the build manifest and its worktree must have been clean.
Preflight reads actual GitHub environment configuration and rejects missing required-reviewer
protection for `release-approval`, `pypi`, `crates-io`, `r-universe` and `github-release`.
Those environments and reviewer rules are external prerequisites; this task creates none.
Only the preflight gets additional Actions read access for that inspection. Only Python's
publisher gets OIDC; only the final release attachment job gets repository contents write.

Configure `CARGO_REGISTRY_TOKEN` in the crates environment after namespace permission checks.
The Rust job publishes core first, waits for its registry visibility, then publishes CLI/WASM.
It installs the real CLI from the registry without a local core patch and runs the installed
artifact acceptance. Cargo performs normal registry packaging from the exact tagged source;
local dry-run crate bytes and receipts remain their separately identified build evidence.

For R, configure `OBA_R_UNIVERSE_REGISTRY` as `<org>/<org>.r-universe.dev`, install the
R-universe app externally and grant a registry-scoped `R_UNIVERSE_REGISTRY_TOKEN` only to the
protected R job. Its step preserves other package entries and records this exact source tag
plus `subdir: packages/r`, then commits/pushes that registry entry. R-universe builds and actual
public installation remain separate asynchronous acceptance, not asserted from registration.
CRAN submission remains a separate owner decision.

The final protected job attaches all verified distributions, conformance reports, notices and
checksums to a GitHub release for the already-existing tag. No job creates the tag. All publisher
jobs depend on successful protected preflight; rejected/missing gates prevent them running.
Remote workflow execution, registry/r-universe configuration and actual publication remain
pending. Authoring these definitions does not complete F7 or M6.

Implementation references: [PyPA trusted publisher action](https://github.com/pypa/gh-action-pypi-publish),
[R-universe registry format](https://docs.r-universe.dev/publish/set-up.html), and
[GitHub environment inspection](https://docs.github.com/en/rest/deployments/environments#get-an-environment).
