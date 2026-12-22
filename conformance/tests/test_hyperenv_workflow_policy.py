"""Public forks must not execute repository code on ACE's AWS runner role."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
TRUSTED_PR = (
    "github.event_name != 'pull_request' || "
    "github.event.pull_request.head.repo.full_name == github.repository"
)


@pytest.mark.parametrize(
    "filename,job",
    [
        ("ci.yml", "changes"),
        ("ci.yml", "cards"),
        ("modelica.yml", "modelica"),
        ("axon-pod.yml", "pod"),
    ],
)
def test_independent_pr_entry_jobs_require_a_same_repository_head(filename, job):
    workflow = yaml.safe_load((ROOT / ".github/workflows" / filename).read_text())
    assert TRUSTED_PR in workflow["jobs"][job]["if"]


def test_all_workflow_jobs_route_to_hyperenv_without_a_hosted_fallback():
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        for name, job in yaml.safe_load(path.read_text())["jobs"].items():
            assert isinstance(job["runs-on"], list), (path.name, name)
            assert job["runs-on"][0] == "hyperenv:${{ github.run_id }}", (path.name, name)
            assert job["runs-on"][1] == "hyperenv-config:instance=m7a.4xlarge,spot=true"
