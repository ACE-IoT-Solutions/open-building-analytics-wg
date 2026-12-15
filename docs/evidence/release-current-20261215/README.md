# Current-source F7 dry-run admission

This is the current local release preparation on main `59a1723b6695a0e624a785bd3e0caf503ea39dc4`.
The five earlier F7 commits were integrated into a new isolated branch. Conflicting old Rust
report/matrix files were discarded in favor of current main evidence, then Rust was actually
rerun against the integrated source. The original F7 worktree, bundles and historical receipts
remain unchanged; [their receipt](../release-dry-run/README.md) retains its earlier scope.

The final downloadable set is `/tmp/oba-f7-current-artifacts-20261215/artifacts`.
[Acceptance](acceptance.json) and [checksums](SHA256SUMS) identify all23 release files plus the
checksum manifest. [Compressed source manifest](source-manifest.json.gz) records the exact
source inventory and clean producer commit `12b4b44f13b00b75f87a4bf2fa8f074fe8e799f2`.
Later web catalog refreshes/evidence do not change scientific or package source bytes.

## Actual current-source artifacts

| Package         | Verification                                                                                                                                                                                                                                                                                                       |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Python          | Complete current-source sdist→wheel comparison covers every wheel member and all authoritative sdist bytes, including JSON, licenses and metadata. Exact existing artifacts remain reusable; a fresh actual installed run against this current corpus passes2,737 cases per loader,110 raw cards and full outputs. |
| Rust            | New source-bound core/CLI crates; extracted Rust1.85 tests,2,737-case independent external consumer and2,737-case installed CLI check pass. Current APAR diagnostic optimization is included; old b9 crates are not reused.                                                                                        |
| Browser binding | New crate and actual browser JS/WASM archive built after extraction against the new extracted core using Rust1.85/wasm-pack0.15.1. Its actual JS/WASM checks110 descriptions and355 independent ECON cases.                                                                                                        |
| R               | Fresh source tarball, clean R CMD check, isolated-library installation and110 description/card/source-manifest checks on the pinned current dependency image.                                                                                                                                                      |
| Axon/Fantom     | Fresh Xeto compilation, real pod build and standalone installed1,005-case check, with exact source/image/bindings/pod witnesses. Fixed-container lease released before Root's separate VPACC run. No private runtime image redistributed.                                                                          |
| SQL/CDL         | Fresh source/contract/card/vector archives; each executes34 independent canonical FC01 cases after unpacking outside checkout. Declared PostgreSQL, wider-family and expressibility boundaries remain unchanged.                                                                                                   |

The fresh seven reports match all current digests: Python/Rust2,737 each,
PostgreSQL/R/Axon1,418 each and DuckDB/CDL1,005 each. Matrix coverage remains285 verified,
309 unimplemented and66 not expressible across110 cards. No rule, vector, expected value,
status, capability, scientific API or version was changed for this admission. The WASM manifest
retains only the previously reviewed matching core version/license packaging overlay.
These are educational reference screening rules, not commissioned controls.

The package receipts identify live installed/source-equivalence checks; the original Python
artifact hashes and original installed receipt remain preserved alongside the fresh live check.
One consumer launch was rejected before execution because its new working directory did not
yet exist. The [first-failure record](consumer-launch-first-failure.json) is retained; creating
the owned directory first allowed the actual consumer run. No numerical outcome was changed.

## Required checks and remote boundary

`make lint` passes, including the inherited SHA-bound archived-link-origin checker. Release and
conformance unit checks pass1,101 tests with one PostgreSQL ASCII-ingress check skipped because
no explicit isolated PostgreSQL DSN was supplied. Root then provided a fresh isolated UTF-8
PostgreSQL database; rerunning the exact parametrized ASCII-ingress test passes both engines
(2 passed, no skips), closing that gap while retaining the first skip log. Workspace Rust fmt/clippy/tests
and the native WASM target build pass. Web TypeScript,71 unit tests, lint, formatting and production
build pass using the actual extracted release WASM. The existing Vite chunk-size advisory is
retained in logs. No browser timing test was run in this packaging batch. All first command logs
are retained under [logs](logs/); the earlier historical failures remain separately scoped.

The [workflow-registration receipt](remote-workflow-registration.json) lists the five currently
registered remote workflows. The new `release.yml` is absent from default main, so no remote
workflow_dispatch was attempted before merge. Root must review/merge this draft PR, then run the
ordinary no-publish path, for example:

```sh
gh workflow run release.yml --repo ACE-IoT-Solutions/open-building-analytics-wg \
  --ref main -f reference=post-merge-f7-dry-run -f publish=false
```

No tag, release, registry publication/reservation, deployment, settings change or publisher job
was invoked. The [release checklist](../../release-checklist.md) retains concrete future publisher
jobs behind manual opt-in, repository enablement, exact clean-tag/source/portal checks and actual
reviewer-protected environments. Remote dry-run acceptance and external registry/r-universe/
trusted-publisher setup remain pending. This local delivery does not complete F7, M6 or the full
workplan goal. Quiz, outreach, portal archival and public private-runtime naming remain held.

The existing27 release input/permission controls are also wired into Python PR CI and the
ordinary release dry-run before assembly; publisher jobs remain gated and uninvoked.
