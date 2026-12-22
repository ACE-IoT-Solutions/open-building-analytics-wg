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


@pytest.mark.parametrize(
    "filename,job,language", [("modelica.yml", "modelica", "cdl"), ("axon-pod.yml", "pod", "axon")]
)
def test_standalone_manufacturing_never_starts_when_its_dependencies_are_unchanged(
    filename, job, language
):
    workflow = yaml.load(
        (ROOT / ".github/workflows" / filename).read_text(), Loader=yaml.BaseLoader
    )
    assert "schedule" not in workflow["on"]
    steps = workflow["jobs"][job]["steps"]
    scope = next(i for i, step in enumerate(steps) if step.get("id") == "scope")
    assert "scripts/ci/change_plan.py" in steps[scope]["run"]
    assert "workflow_dispatch" in steps[scope]["env"]["OBA_FULL_AUDIT"]
    assert steps[0]["with"]["fetch-depth"] == "0"
    for step in steps[scope + 1 :]:
        assert f"steps.scope.outputs.{language} == 'true'" in step["if"]


def test_older_retries_cannot_preempt_newer_source_and_stale_heads_stop_before_planning():
    for filename, job in [
        ("ci.yml", "changes"),
        ("axon-pod.yml", "pod"),
        ("modelica.yml", "modelica"),
    ]:
        workflow = yaml.safe_load((ROOT / ".github/workflows" / filename).read_text())
        assert workflow["concurrency"]["group"].endswith("-${{ github.sha }}")
        steps = workflow["jobs"][job]["steps"]
        head = next(i for i, step in enumerate(steps) if step.get("id") == "head")
        assert steps[head]["uses"] == "./.github/actions/current-source"
        planner = next(step for step in steps if step.get("id") in {"paths", "scope"})
        assert planner["if"] == "steps.head.outputs.current == 'true'"
    ci = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    assert "needs.changes.outputs.current == 'true'" in ci["jobs"]["conformance"]["if"]
