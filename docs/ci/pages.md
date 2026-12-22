# Test once, publish the tested artifact

CI runs for pull requests, `main` and manual dispatches. A
[changed-input plan](incremental.md) selects scientific and card-validation work.
Required Python, Rust, SQL, R, Axon and CDL jobs run independently on HyperEnv.
Evidence assembly checks required results and explicitly planned skips. The web job downloads
that run's evidence snapshot, builds the portal and runs its complete unit,
browser, mounted-path and accessibility checks against those assets.

```mermaid
flowchart LR
  source[Source and card checks] --> evidence[Native conformance]
  native[Parallel language jobs] --> evidence
  evidence --> portal[Build and test portal]
  portal --> artifact[Tested Pages artifact]
  artifact --> merge[Merge passing PR to deploy]
  merge --> identity[Verify source tree and CI identity]
  identity --> publish[Deploy exact tested archive]
```

The web job uploads `github-pages` only after `make web` succeeds. That target
already includes the complete browser suite, including the sample lab, equipment
discovery and performance checks. The release marker records the tested commit,
CI run, source head and checked-out Git tree. No site compilation or tests run
after the artifact is uploaded.

## Promotion after passing CI

Merge to `deploy` after CI passes. A `deploy` push starts only the promotion
workflow; it does not start another CI run. The publisher selects a completed,
successful run of this repository's `ci.yml` with an identical source tree and a
retained Pages artifact. It refuses forks, other repositories, other workflows,
failed or unfinished runs, expired artifacts, and different source trees.

The publisher downloads the selected artifact, reads its release marker without
extracting the archive, and checks its CI run, source head and tested tree. It
then transfers the same `artifact.tar` to Pages. It has no checkout, compiler,
package installation or test suite. The archive's site bytes remain unchanged.

A squash merge may change the commit SHA while keeping the tested tree identical.
The release marker continues to identify the actual tested commit and run; the
Pages deployment records the deployment branch commit. This avoids retesting an
identical source tree while retaining both identities.

If promotion fails because CI is unfinished, finish CI and rerun promotion.
Manual dispatch on `deploy` optionally accepts `ci_run_id` to select a particular
successful run; all identity and artifact checks still apply. Automatic selection
searches the latest 100 successful CI runs. After artifact expiration, fresh CI is
required. The Pages artifact's retention is the upload action's one-day default.

## Evidence transfer

The SQL job runs its missing-artifact controls before building the four installed
production SQL distributions. It qualifies both engines with those interpreters
and uploads the reports. Native conformance downloads those reports and prepares
matching interpreters; existing content/runtime validation decides whether reuse
is valid. A mismatch still requires genuine native execution. The web job receives
the reports and matrix from this same CI run before generating its catalog.

PostgreSQL jobs use 17.12 with UTF8/C/C, matching native qualification. The R matrix
runs the two pinned versions in parallel. Its complete cold campaign has a bounded
120-minute budget because 30-minute runs were cancelled during conformance. No
package checks, vectors or container resource limits were removed.

## Verification

Actionlint validates the workflows. Python contract tests exercise artifact
identity rejection without extracting or changing site bytes. Frontend tooling
tests execute the actual publisher selection script against mocked GitHub API
responses, including squash-merge equivalence, failed runs, forks, expired or
ambiguous artifacts, and changed source trees. Shared dependency tests cover
native failure propagation and runner routing.

The external Python package acceptance check verifies authored bytes and the
utility build hook's generated resource closure separately. Its rebuilt wheel
passed 127 byte-exact bundled cards and 3,405 cases with each of two loaders.
Full remote CI remains the publication gate. No measured end-to-end speedup is
claimed until the new flow completes.
