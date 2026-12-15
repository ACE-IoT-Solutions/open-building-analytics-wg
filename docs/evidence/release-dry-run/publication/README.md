# Prepared publication automation

This revision adds concrete future publishing jobs after the locally accepted dry run.
It does not execute them. The original F7 bundle, hashes and numerical evidence remain unchanged.
F7 is not declared complete: remote workflow acceptance, configured namespaces/registries,
protected environments, trusted-publisher identity, R-universe setup and real publication remain
external requirements. CRAN stays separate; owner-held actions stay held.

The [release checklist](../../../release-checklist.md#prepared-publication-jobs-not-executed)
records the exact opt-in variables, protected environments, scoped credentials and source gates.
Only manual dispatch on an existing version tag with explicit publishing opt-in can pass.
Ordinary tag/manual builds have no registry credentials or OIDC permission. The protected
preflight requires successful artifact verification, exact clean tagged source, repository
identity, matching portal-accepted commit and actual required-reviewer environment protection.
Missing protection is rejected even if GitHub automatically creates an empty environment.

Prepared jobs use the verified Python files with PyPI trusted publishing, publish Rust core
before CLI/WASM and verify registry-installed CLI, register the exact R source tag without
overwriting other entries, and attach all six distributions/conformance/notices/checksums to a
GitHub release for an existing tag. No tag is created. R-universe build/install acceptance is
not inferred from registering its source entry.

Twenty-seven local tests pass, including disabled/dirty/mismatched-source and unprotected-env
controls, preservation of unrelated R registry entries, and static permission/DAG checks.
They perform no registry/API/tag/release/settings mutation. Existing dirty-worktree local proof
is explicitly unsuitable for future publication; actual publishing requires a new clean-tag
build. All prior19 complete-payload/metadata/adversarial controls remain active.

The repository-wide relative-link check reports12 preexisting links in archived ECON note
preimages on this b9-derived base. The earlier F7 summary incorrectly grouped that check as
passing; its raw failure log was already retained. Root independently corrected the checker
and SHA-bound origin registry in PR47 commit9cf860a0 without changing frozen source bytes.
This isolated branch does not duplicate that correction. The new release-document links resolve.
Actionlint first reported an unused retry variable; the loop now reports its attempt, and
final actionlint passes. First diagnostic output is retained with final validation logs.
