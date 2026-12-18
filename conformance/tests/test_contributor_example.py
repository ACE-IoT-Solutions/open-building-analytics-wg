"""Keep the documented one-rule contribution path executable and its hand boundary useful."""

import json
from pathlib import Path
import shutil
import subprocess

import pytest

from scripts.contributor_example import prepare, run, sha
from scripts.validate_cards import validate


@pytest.fixture(scope="module")
def prepared(tmp_path_factory: pytest.TempPathFactory) -> Path:
    project = tmp_path_factory.mktemp("contributor") / "project"
    prepare(project)
    cards, errors = validate(project)
    assert len(cards) == 1 and errors == [], errors
    return project


@pytest.fixture
def project(prepared: Path, tmp_path: Path) -> Path:
    destination = tmp_path / "project"
    shutil.copytree(prepared, destination)
    return destination


def test_documented_registration_runs_eight_hand_cases(project: Path, tmp_path: Path) -> None:
    output = tmp_path / "actual"
    assert run(project, output) == 0
    report = json.loads((output / "report.json").read_text())
    assert len(report["results"]) == 8
    assert all(row["pass"] is True and row["level"] == 2 for row in report["results"])
    assert {row["ruleId"] for row in report["results"]} == {"oba.ahu.pressure-above-limit"}
    assert len(list(output.glob("*.actual.json"))) == 8
    assert json.loads((output / "exit.json").read_text()) == {"exit": 0, "drift": []}
    scope = json.loads((output / "scope.json").read_text())
    assert scope["rawBeforeComparison"] and not scope["registeredProductionRule"]
    assert scope["upstreamEvaluatorImports"] == []


def test_equality_vector_kills_inclusive_predicate_through_comparison(
    project: Path, tmp_path: Path
) -> None:
    relative = "packages/python/src/open_building_analytics/rules/oba/ahu/pressure_above_limit.py"
    path = project / relative
    text = path.read_text()
    assert text.count('] > params["limit"]') == 1
    path.write_text(text.replace('] > params["limit"]', '] >= params["limit"]'))
    manifest = json.loads((project / "prepared.json").read_text())
    manifest["files"][relative] = sha(path)
    manifest["authorizedMutation"] = "Strict tutorial comparison replaced with inclusive boundary"
    (project / "prepared.json").write_text(json.dumps(manifest))
    output = tmp_path / "mutant"
    assert run(project, output) != 0
    observed = json.loads((output / "observed.json").read_text())
    assert len(observed) == 1 and observed[0]["caseId"] == "boundary"
    assert any(error.startswith("raw:") for error in observed[0]["errors"])
    assert "First tutorial mismatch: boundary" in (output / "stderr.log").read_text()
    assert len(list(output.glob("*.actual.json"))) == 1
    assert not (output / "report.json").exists()


def test_changed_hand_fixture_refuses_before_process(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = project / "rules/oba/ahu-pressure-above-limit/vectors/boundary/expected.json"
    path.write_text("{}")

    def forbidden(*args, **kwargs):
        raise AssertionError("Changed fixture must not start an evaluator")

    monkeypatch.setattr(subprocess, "run", forbidden)
    with pytest.raises(ValueError, match="Prepared tutorial input changed"):
        run(project, tmp_path / "refused")


def test_existing_project_and_output_are_preserved(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = (project / "prepared.json").read_bytes()
    with pytest.raises(FileExistsError):
        prepare(project)
    assert (project / "prepared.json").read_bytes() == before
    output = tmp_path / "existing"
    output.mkdir()
    (output / "keep.txt").write_text("retained evidence")

    def forbidden(*args, **kwargs):
        raise AssertionError("Existing output must not start an evaluator")

    monkeypatch.setattr(subprocess, "run", forbidden)
    with pytest.raises(FileExistsError):
        run(project, output)
    assert (output / "keep.txt").read_text() == "retained evidence"
