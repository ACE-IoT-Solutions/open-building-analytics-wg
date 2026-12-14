"""CLI capability admission: declared gaps skip, while undeclared kernels cannot masquerade as support."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
UNKNOWN = "oba.test.unregistered"


@pytest.fixture
def project(tmp_path):
    source = ROOT / "packages/python/src/open_building_analytics"
    destination = tmp_path / "packages/python/src/open_building_analytics"
    shutil.copytree(
        source, destination, ignore=shutil.ignore_patterns("legacy", "data", "__pycache__")
    )
    (tmp_path / "spec").mkdir()
    shutil.copyfile(ROOT / "spec/VERSION", tmp_path / "spec/VERSION")
    (tmp_path / "conformance").mkdir()
    shutil.copyfile(ROOT / "conformance/provenance.py", tmp_path / "conformance/provenance.py")
    for directory in ["g36.mzvav/fc01", "g36.mzvav/fc04", "oba/sensor-flatline"]:
        source_rule = ROOT / "rules" / directory
        shutil.copytree(source_rule, tmp_path / "rules" / directory)
    clone = tmp_path / "rules/oba/unregistered"
    shutil.copytree(ROOT / "rules/oba/sensor-flatline", clone)
    card = json.loads((clone / "card.yaml").read_text())
    card.update(id=UNKNOWN, status="draft", reviewers=[])
    card["implementations"]["python"].update(path=None, status="not_implemented")
    (clone / "card.yaml").write_text(json.dumps(card))
    return tmp_path


def run_cli(
    project: Path, pattern: str = "*"
) -> tuple[subprocess.CompletedProcess[str], dict[str, Any]]:
    out = project / "results.json"
    environment = dict(os.environ, PYTHONPATH=str(project / "packages/python/src"))
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "open_building_analytics.conformance",
            "--rules",
            pattern,
            "--out",
            str(out),
        ],
        cwd=project,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.is_file(), result.stdout + result.stderr
    return result, json.loads(out.read_text())


@pytest.mark.parametrize("status", ["not_implemented", "implemented", "verified"])
def test_python_cli_declared_gap_and_unregistered_claims(project, status):
    path = project / "rules/oba/unregistered/card.yaml"
    card = json.loads(path.read_text())
    card["implementations"]["python"].update(
        status=status,
        path=None
        if status == "not_implemented"
        else "packages/python/src/open_building_analytics/rules/oba/sensor/flatline.py",
    )
    path.write_text(json.dumps(card))
    result, report = run_cli(project)
    original = [row for row in report["results"] if row["ruleId"] != UNKNOWN]
    unknown = [row for row in report["results"] if row["ruleId"] == UNKNOWN]
    expected_original = sum(
        len(list(path.parent.glob("vectors/*/case.json")))
        for path in (project / "rules").glob("*/*/card.yaml")
        if json.loads(path.read_text())["id"] != UNKNOWN
    )
    assert len(original) == expected_original and all(row["pass"] for row in original)
    if status == "not_implemented":
        assert result.returncode == 0 and unknown == []
    else:
        assert result.returncode == 1
        expected_unknown = len(list(path.parent.glob("vectors/*/case.json")))
        assert len(unknown) == expected_unknown and all(not row["pass"] for row in unknown)
        assert all(row["differences"] for row in unknown)


def test_python_cli_skips_explicit_gap_even_if_kernel_exists(project):
    path = project / "rules/oba/sensor-flatline/card.yaml"
    card = json.loads(path.read_text())
    card["implementations"]["python"].update(path=None, status="not_implemented")
    path.write_text(json.dumps(card))
    result, report = run_cli(project)
    assert result.returncode == 0
    expected_count = sum(
        len(list(path.parent.glob("vectors/*/case.json")))
        for path in (project / "rules/g36.mzvav").glob("*/card.yaml")
    )
    assert len(report["results"]) == expected_count
    assert all(row["pass"] for row in report["results"])
    assert {row["ruleId"] for row in report["results"]} == {"g36.mzvav.fc01", "g36.mzvav.fc04"}


def test_python_cli_no_implemented_cases_is_not_a_passing_run(project):
    result, report = run_cli(project, UNKNOWN)
    assert result.returncode == 1
    assert report["results"] == []


def test_python_cli_preserves_exact_tiny_denominator(tmp_path):
    """The decimal rounds to binary20+2**-20; its estimate is exactly-629145600%."""
    report, diagnostics = tmp_path / "report.json", tmp_path / "diagnostics.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "open_building_analytics.conformance",
            "--rules",
            "g36.mzvav.fc06",
            "--out",
            str(report),
            "--diagnostics-out",
            str(diagnostics),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    case = next(
        row
        for row in json.loads(diagnostics.read_text())
        if row["caseId"] == "tiny-nonzero-denominator"
    )
    assert case["diagnostics"]["estimatedOutdoorAirFraction"] == [None, -629145600, -629145600]
