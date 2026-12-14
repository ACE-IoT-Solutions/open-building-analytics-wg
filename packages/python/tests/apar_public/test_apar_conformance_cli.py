"""Normal Python CLI adapter and exact APAR comparison contract."""

import json
from pathlib import Path
import subprocess
import sys

from open_building_analytics.conformance import compare

ROOT = Path(__file__).resolve().parents[4]


def test_normal_cli_uses_explicit_binding_and_preserves_all_selected_cases(tmp_path):
    output, diagnostics = tmp_path / "report.json", tmp_path / "diagnostics.json"
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "open_building_analytics.conformance",
            "--rules",
            "apar.r04",
            "--out",
            str(output),
            "--diagnostics-out",
            str(diagnostics),
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert process.returncode == 0, process.stdout + process.stderr
    expected = {
        json.loads(path.read_text())["id"]
        for path in (ROOT / "rules/apar/r04/vectors").glob("*/case.json")
    }
    report = json.loads(output.read_text())
    assert len(report["results"]) == len(expected)
    assert {row["caseId"] for row in report["results"]} == expected
    assert all(
        row["ruleId"] == "apar.r04" and row["pass"] and not row["differences"]
        for row in report["results"]
    )
    capture = json.loads(diagnostics.read_text())
    assert len(capture) == len(expected)
    assert {row["caseId"] for row in capture} == expected
    assert all("occupancyElapsedSeconds" in row["diagnostics"] for row in capture)


def test_apar_comparison_cannot_borrow_canonical_duration_tolerance():
    expected = {"raw": [True], "confirmed": [True], "summary": {"activeSeconds": 60}}
    actual = {**expected, "summary": {"activeSeconds": 60.00000000000001}}
    assert not compare(actual, expected, 1)  # Existing canonical comparison is unchanged.
    assert compare(actual, expected, 1, strict=True)


def test_unknown_selector_is_not_an_empty_success_report(tmp_path):
    output = tmp_path / "report.json"
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "open_building_analytics.conformance",
            "--rules",
            "apar.unknown",
            "--out",
            str(output),
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert process.returncode == 1
    assert "not_implemented" in process.stderr
    assert json.loads(output.read_text())["results"] == []
