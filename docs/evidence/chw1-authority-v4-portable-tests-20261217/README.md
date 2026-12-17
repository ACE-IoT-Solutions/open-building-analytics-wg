# CHW v4 and OA v3 source-only portable-test amendment

Root's extracted-crate tests exposed repository-relative fixture paths. Only two cfg(test)
source literals change: ../../../.. → _generated/test-fixtures. Both whole private candidate
modules are #[cfg(test)] in lib.rs. No scientific expressions/assertions/expected bytes change.
Old and proposed raw sources, exact prior/new contracts/indexes and source-tooling guards are
frozen separately. No new worktree was created; the unexecuted R ECON draft is preservedbe143763.

CHW v4 contractfb1445802114ab3f1cf3f0d1442c117baf65b242133db90dd097b66789862e72;
index6f1d6a6a9385ac91f03366f84a354f1f347d5f2d4b0e6774fb872228c27d72aa.
Only oldec2a6132… tests.rs moves to an immutable .rs.witness. Other932 paths/hashes,933 byte
witnesses,66 independent request/expected identities, all math, card/membership/registry and
original v1/v2/v3 proofs stay exact. The d419 historical authoring-schema witness is unchanged.
New source-only current-test guard binds61596037… exactly and its one-literal raw inverse.
The earlier6752 proposal is not adopted. OA's analogous336f→07e2 amendment is documented in its
separate namespace;1251 bytes and101 independent cases remain preserved.

Current test source is a SOURCE/BUILD tooling guard, not an installed runtime resource.
Authoring preparation and profile-source validation enforce exact current source. Python SDK
runtime only reads the historical witness and accepts absence of live Rust test source.
Both historical CHW witnesses reject missing/changed/internal-same-hash aliases. Package hooks
and Rust bundle/build verification enforce alias refusal. Rust build verifies its own current
crate test source; Python sdist carries a separately named build-only source-tooling sidecar.
Extracted sdist wheel metadata assembly verifies that sidecar without repository fallback;
wheel output omits it. Installed Python does not need a live Rust test file.

Metadata-only tests exercise exact inverse moves, current-source drift/unknown epoch, required
historical aliases at actual Python preaccess, authoring versus runtime separation, and both
source→sdist/extracted→wheel metadata assembly paths. No initialize()/hatch build, compiler,
package install, scientific evaluator, SQL backend, browser or timing is invoked by those tests.
Root performs actual artifact qualification and source-bound report refresh afterward.

Historical contexts restore their own old test bytes and native pairs only in isolated test
fixtures. Current gates use current pairs. The six shared/source anchors compose an exact
full-byte before/after inverse to baseline746, then the existing exact OA/CHW historical chain.
Unknown source mutations remain visible; no generic cfg(test), path or module exemption exists.
First unexecuted intermediate anchor ledgers are retained rather than silently replaced.

No shared specification, canonical card/status, profile registry, expected value, normal-report
helper or provenance collector is changed. Python/Rust language source digests necessarily
change from package/gate/build anchors; other normal language digests are separately checked.
Prior normal Python/Rust executions cannot be restamped as current after this amendment.

Validation completed without any scientific call: first19 new metadata tests PASS; first129
historical/metadata compatibility tests PASS. Both sdist sidecar and extracted-wheel assembly
checks are included in19, not actual package builds. Ruff/format, explicit-interpreter Pyrefly
(0errors,1inheritedignored), Rust sourcefmt, deterministic bundle check and500-line check PASS.
No numerical or native replay was used to refresh expected values or stronger capture claims.
