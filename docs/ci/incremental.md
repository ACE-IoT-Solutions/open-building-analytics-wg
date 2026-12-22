# Verification by changed inputs

A portal edit must not start native rule campaigns. `scripts/ci/change_plan.py`
compares a pull request with its merge base, or a push with its actual predecessor.
Manual incremental runs compare the latest commit; `full_audit: true` explicitly
requests a complete replay. Missing comparison history is an error, not evidence
that nothing changed.

The plan uses the same dependency paths as the per-rule evidence fingerprints.
It records selected rule/language pairs, named profiles, card/vector validators,
package checks and the changed paths responsible for each selection. The
`ci-change-plan` artifact and Actions step summary make the decisions reviewable.

| Change | Scientific work |
| --- | --- |
| Portal source, SCSS or browser tests only | No native campaign or card/vector validation |
| One rule's vectors | That rule's implemented language scopes |
| One leaf implementation | Its dependent rule/language scopes |
| Shared evaluator, execution schema or normative semantics | All dependent scopes |
| Card teaching prose or another language's capability | Card validation; unchanged scientific scopes are preserved |
| Unrelated role-registry entry | No replay for rules that do not consume it |
| Named-profile authority or shared profile inventory | Conservatively select the profile campaigns |
| Explicit full audit | Complete native verification |

Python, Rust and SQL incremental runners restrict execution to the plan's affected
rules. Existing receipt rows for other rules retain their original fingerprints,
runtime fields and failures/staleness. Partial refreshes cannot assign a new runtime
context to observations from a different context. Missing or legacy evidence is
never stamped as freshly verified. A missing receipt does not cause an unrelated
rule to execute during a scoped campaign.

R, Axon and CDL retain their existing conservative package/batch manufacturing
boundaries when their scientific inputs change. Their package-level checks and
batch producers have coupled installed-library/parity contracts; they are skipped
entirely for portal-only changes. This change does not claim independent per-rule
batch execution for those three packages.
Standalone Modelica and Fantom workflows consult the same plan before installing
compilers or containers. Explicit manual dispatch still runs their complete audit.

## UI-only publication

The metadata assembly job still checks the selected jobs' results, reads existing
receipts and rebuilds the catalog. It does not install a SQL qualification runtime,
start PostgreSQL, or execute Python/Rust/SQL rule campaigns when no scientific
inputs changed. The web job then builds and tests the portal. Publishing promotes
its tested archive as described in [Pages publication](pages.md).

Existing scientific gaps remain visible as stale, failing or unverified cells;
a UI change does not turn them into new verification claims. Changed native rules
must have current verified cells, and changed named profiles require their own
qualified reports. Unknown requested rules/profiles fail closed. An unexpected
failed or cancelled job cannot be excused by an unchanged decision.

The guard permits only explicitly planned skips, on pushes as well as pull
requests. The web job explicitly requires successful planning and metadata assembly
so skipped scientific ancestors do not accidentally suppress the UI build.

## Full audits and schedules

The old daily full-replay cron was removed from `main` in
[PR #63](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/63).
The old weekly Modelica compilation was removed in
[PR #64](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/64).
The new CI workflow has no automatic full replay. Use manual `full_audit: true`
when a deliberate complete qualification is wanted. Ordinary UI publication does
not backfill the entire historical scientific backlog.

Tests use real Git commits to check UI-only, leaf, shared-runtime, vector,
prose-only, deletion and explicit-audit selection. Protocol fixtures verify that
only selected native commands execute and unrelated receipt bytes/fingerprints
are retained. These tests validate CI/cache mechanics; they do not establish
independent numerical conformance.

A real-repository metadata-only exercise invoked zero native runners and preserved
all 18 global/profile receipt files byte-for-byte. Metadata regeneration took
221.91 seconds locally; this is a metadata measurement, not an end-to-end browser
or publication timing. The [recorded result](../reports/2026-12-22-rule-aware-ci.json)
does not claim the legacy scientific gaps were newly qualified.

## Superseded retries

An observed HyperEnv retry of an older cancelled run preempted the newer CI run
because they shared a PR-wide concurrency group. CI, Modelica and Fantom now key
concurrency by source revision. A shared current-source guard checks the live PR
or branch head before planning; superseded retries skip validation rather than
cancelling themselves and potentially triggering another automatic retry. A stale
run cannot produce a new tested Pages artifact.
