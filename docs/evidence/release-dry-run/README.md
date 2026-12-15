# Six-package release dry run

The preserved initial bundle is `/tmp/oba-f7-artifacts-20261215/artifacts`. The final bundle
at `/tmp/oba-f7-final-artifacts-20261215/artifacts` additionally delivers the actual extracted
browser-binding crate and compiled browser JS/WASM archive. The independent verifier accepts
**23 files plus SHA256SUMS**. [Acceptance](acceptance.json) records every artifact checksum,
source/implementation digests, versions and external prerequisites. No registry publication,
tag/release creation, namespace reservation, GitHub setting change, upstream message or held
action occurred. These are educational reference screens, not commissioned controls.

The numerical source base is `b9de56c0`. The packaging overlay adds the exact existing
`oba-rules = "=0.1.0"` dependency to the WASM manifest, the MIT code/CC BY4 metadata license
expression and its LICENSE/NOTICE. No version was bumped. Cards, expected values, vectors,
kernels, APIs, capabilities and spec text stay unchanged. The existing spec changelog remains
unchanged because no spec release occurred.

Only the Rust implementation digest changed. Its actual installed native CLI produced a fresh
2,737/2,737 report against the explicit fixture root; matrix validation followed. Other producer
digests remain exact. The seven reports retain Python/Rust2,737, PostgreSQL/R/Axon1,418 and
DuckDB/CDL1,005. Coverage stays285 verified/309 unimplemented/66 not expressible. The manifest
records dirty-worktree provenance and exact source hashes, not an existing public release tag.

| Distribution | Actual artifact verification |
|---|---|
| Python | Prior actual sdist→wheel; wheel/source modules and110 raw cards rechecked byte-for-byte. Archive/consumer hashes and independent installed2,737-case receipt retained. |
| Rust | Core/CLI crates match authored source and bundled bytes. Extracted Rust1.85 tests and2,737-case external consumer/installedCLI receipts retained; actual110-card catalog re-executed. |
| Browser | Actual source crate built after extraction against extracted core on Rust1.85/wasm-pack0.15.1. Exact downloadable browser JS/WASM initialized in Node;110 descriptions and355 frozen ECON success/error cases match independent expectations. |
| R | New source tarball built in recorded pinned dependency image; R CMD check StatusOK; fresh-library install validates110 descriptions/cards and installed-source manifest. |
| SQL | Native queries/contracts/cards/vectors/harness unpacked outside checkout. Real DuckDB executes independent FC01 cases. No SQL ECON capability added. |
| Axon | Metadata checked, real Xeto compiled, actual Fantom pod built/installed;1,005 canonical cases pass. Exact source/image/pod/bindings witnesses retained. No private runtime/container image redistributed. |
| CDL | Actual source/CXF/Modelica archive unpacked outside checkout; locked Cargo graph executor runs independent FC01 cases. No numerical Modelica simulation claimed. |

The final set attaches exact `conformance.json`, all seven reports, six verification receipts,
manifest, license archive and checksums. Unrelated SQL/CDL archives retain their original scoped
native receipts; complete current release reports are attached separately. Prior native artifacts
are reused only when their actual source/corpus digests and archive bytes match.

Actual first failures remain under [_generated](_generated/) and the immutable local attempt
folders. The gzip reproducibility test found an output-filename header; explicitly clearing it
fixed that defect. The first extracted WASM build supplied Cargo patch flags after metadata
inspection; the corrected isolated extraction records the local core patch in `.cargo/config.toml`.
The first manual native report used unsupported `--root`; actual CLI requires `--fixture-root`.
The first browser fixture adapter emitted a bare exception instead of `{"error": ...}`; only the
adapter envelope was corrected. Its actual failed capture/original consumer remain preserved;
no native error or frozen expectation changed.

A corrupted copy of the actual downloadable WASM archive was rejected; the original bundle
then verified unchanged. All8 boundary tests pass, covering missing/extra/changed downloads,
rehashing against native receipts, stale corpus, omitted crate source and first-failure custody.
Ruff, formatting, pyrefly, file length, Node syntax, Prettier and workspace Rust fmt/clippy/tests
pass. Full receipt/log paths are retained in the package receipts.

[Release checklist](../../release-checklist.md) records namespace/registry permissions,
r-universe registration, future protected trusted-publisher setup, core-before-dependent registry
ordering, same-commit portal acceptance and explicit publication authorization. These remain
external prerequisites. Tag/manual triggers assemble no-publish artifacts, publication requests
are rejected, permissions are read-only and the host is stable ubuntu24.04-arm. This workflow has
not yet executed remotely. Deferred quiz and held actions remain unchanged.
