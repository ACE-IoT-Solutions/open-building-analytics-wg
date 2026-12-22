# Publication CI repair

The first ontology publication attempt did not deploy. The
[Pages run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/50917449382)
passed source validation, browser preflight and installed SQL portability, then
reported 12,092 passing tests, 23 skips and one failing metadata fixture.

## Corrections

- The agent-policy fixture omitted `schemaVersion`, which the generated agent
  documentation now requires. The fixture now supplies catalog version 1.1.0;
  the production contract remains strict.
- The separate Python CI job duplicated an older Ruff command that checked
  byte-preserved historical source evidence. It now uses `make lint`, sharing
  the project's source exclusions, package synchronization, types, length and
  link checks with Pages.
- SQL CI used a shallow checkout, omitting a pinned VPACC production witness.
  Python, SQL and final conformance jobs now fetch full history. The source
  witness and byte verification remain unchanged.

These corrections were merged in
[PR #61](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/61).
The [replacement Pages run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/50941172563)
and [replacement CI run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/50941166424)
are the authoritative remote results; starting a run does not establish success.

## Verification

Locally, 61 metadata, production-witness and workflow contract tests passed,
followed by 21 equipment-profile/catalog tests. Actionlint, Ruff and formatting
passed. The shared lint command passed package synchronization, Ruff, formatting
and type checking, then stopped on the preexisting, untracked 1,211-line worktree
inventory. That retained cleanup evidence was not edited or removed. The repaired
remote Python job passed the shared lint gate on its clean checkout.

The earlier R and Axon jobs separately reached their 30-minute job limits.
Their timeouts remain distinct from the deterministic failures above; no timeout
was increased and no scientific check was disabled. An expanded
[HyperEnv smoke run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/50941279303)
passed both pinned native R versions and the capped, offline create/start/copy/exec
lifecycle, plus a capped read-only container. Each lifecycle command has a bounded
timeout. This is infrastructure evidence, not full R or Axon conformance.

Read-only inspection of the replacement jobs showed R dependency compilation and
Axon progressing beyond its previous stopping point into native execution. Full
campaign outcomes and publication still require the linked runs to finish.
Live verification is prepared to check the exact release commit, SHACL downloads,
127 total cards, 106 AHU candidates, 63 single-zone candidates, 39 shared supply-air
temperature candidates, cross-family membership, and both themes after Pages succeeds.
