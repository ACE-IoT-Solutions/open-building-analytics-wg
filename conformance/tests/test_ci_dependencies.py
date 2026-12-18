"""The conformance gate must propagate failures from every required CI job."""

import copy
from pathlib import Path

import pytest
import yaml

from scripts.check_ci_dependencies import LANGUAGE_JOBS, REQUIRED_JOBS, failures, main

ROOT = Path(__file__).resolve().parents[2]


def successful_context() -> dict[str, object]:
    return {
        **{name: {"result": "success"} for name in REQUIRED_JOBS},
        "changes": {
            "result": "success",
            "outputs": {name: "true" for name in LANGUAGE_JOBS},
        },
    }


@pytest.mark.parametrize("event", ["pull_request", "push", "schedule", "workflow_dispatch"])
def test_successful_jobs_allow_conformance(event: str) -> None:
    assert failures(successful_context(), event) == []


@pytest.mark.parametrize("job", REQUIRED_JOBS)
@pytest.mark.parametrize("result", ["failure", "cancelled", "skipped", None])
def test_required_job_failure_blocks_conformance(job: str, result: str | None) -> None:
    needs = successful_context()
    needs[job] = {"result": result}
    assert failures(needs, "pull_request")


@pytest.mark.parametrize("event", ["pull_request", "push", "schedule", "workflow_dispatch"])
def test_unchanged_paths_only_allow_pull_request_skips(event: str) -> None:
    needs = successful_context()
    needs["changes"] = {
        "result": "success",
        "outputs": {name: "false" for name in LANGUAGE_JOBS},
    }
    for name in LANGUAGE_JOBS:
        needs[name] = {"result": "skipped"}
    assert bool(failures(needs, event)) == (event != "pull_request")
    # An unchanged path cannot excuse a failed job.
    for name in LANGUAGE_JOBS:
        broken = copy.deepcopy(needs)
        broken[name] = {"result": "failure"}
        assert failures(broken, event)


@pytest.mark.parametrize("payload", ["null", "[]", "{}", "invalid"])
def test_invalid_dependency_context_fails_closed(
    monkeypatch: pytest.MonkeyPatch, payload: str
) -> None:
    monkeypatch.setenv("OBA_CI_NEEDS", payload)
    monkeypatch.setenv("GITHUB_EVENT_NAME", "pull_request")
    assert main() == 1


def test_workflow_wires_every_required_job_and_guard() -> None:
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    jobs = workflow["jobs"]
    gate = jobs["conformance"]
    assert set(gate["needs"]) == set(REQUIRED_JOBS)
    guard = next(s for s in gate["steps"] if s.get("name") == "Require successful CI dependencies")
    assert guard["run"] == "python3 scripts/check_ci_dependencies.py"
    assert guard["env"]["OBA_CI_NEEDS"] == "${{ toJSON(needs) }}"
    assert gate["steps"].index(guard) < next(
        i for i, step in enumerate(gate["steps"]) if step.get("run") == "make conformance"
    )
    filters = yaml.safe_load(jobs["changes"]["steps"][1]["with"]["filters"])
    for name in LANGUAGE_JOBS:
        assert ".github/**" in filters[name]
        assert "Makefile" in filters[name]
