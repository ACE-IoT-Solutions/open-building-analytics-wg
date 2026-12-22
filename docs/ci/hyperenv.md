# HyperEnv workflow runners

The `main` and `deploy` workflows use ACE's existing HyperEnv GitHub App and ephemeral
AWS runners. The routing follows the organization's existing HyperEnv configuration:

```yaml
runs-on:
  - hyperenv:${{ github.run_id }}
  - hyperenv-config:instance=m7a.4xlarge,spot=true
```

Every job is routed explicitly, including metadata checks, release dry runs and Pages
deployment. Superseded CI runs are cancelled. Release approvals, publication controls,
source checks, numerical verification and browser timing budgets remain in force.
There is no GitHub-hosted fallback.
The [Pages artifact flow](pages.md) builds and tests in CI, then promotes the tested
archive after a matching-source merge without repeating the verification pipeline.
Independent PR entry jobs require a head from this same repository; fork PR source
is not executed on ACE's AWS role. With owner approval, the shared Default runner
group now permits public repositories. Its existing `visibility: all` policy remains.
The repository also requires approval for **all external contributors'** fork workflow
runs. This server-side policy applies even if a PR edits the workflow's own job guards.

## Native R architecture

The existing ARM R images remain in `packages/r/container/runtime-lock.json`.
Separately pinned AMD64 images support the x86 HyperEnv pool, using the same R
versions (4.6.2 and 4.5.3). The selector rejects unsupported architectures and versions;
an ARM image digest is never interpreted as an x86 image. Registry manifest bodies
were fetched and checked against both new architecture-specific digests.

`scripts/r_runtime.py` selects the host-native pin for package checks and release
assembly. `scripts/ci/setup-podman.sh` establishes one rootful Podman engine on the
ephemeral runner, preserving the existing cgroup and memory constraints.

## Verification and operation

The manually dispatched `HyperEnv runner smoke` workflow checks that GitHub reports
a self-hosted x86 runner and executes both pinned R versions. This is a bootstrap and
runtime check, not a substitute for the normal full R package/conformance jobs.

```sh
actionlint
uv run pytest conformance/tests/test_r_runtime_selection.py conformance/tests/test_ci_dependencies.py scripts/release/test_publication.py scripts/release/test_upload_scope.py
gh workflow run hyperenv-smoke.yml --ref main
```

The migration was integrated through PRs
[#56](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/56) and
[#57](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/57).
Static workflow validation, 63 contract tests and five routing/fork-policy tests passed.
The [remote smoke run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/50912227715)
passed on an actual self-hosted x86 runner with both R versions. Details are in the
[migration report](../reports/2026-12-21-hyperenv-and-ontology.md).
