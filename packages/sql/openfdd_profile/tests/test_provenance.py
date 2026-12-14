"""Actual CLI negative claims; test-only copies never alter the frozen oracle corpus."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from packages.sql.openfdd_profile import evaluate  # noqa: E402
from packages.sql.openfdd_profile.source import PACKAGE  # noqa: E402
from packages.sql.openfdd_profile.transport import read_csv  # noqa: E402


def selected_root(tmp_path):
    root = tmp_path / "selected"
    shutil.copytree(
        PACKAGE, root / "packages/sql/openfdd_profile", ignore=shutil.ignore_patterns("__pycache__")
    )
    shutil.copytree(ROOT / "rules/openfdd/fc1", root / "rules/openfdd/fc1")
    return root


def cli(root, output, *extra):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "packages.sql.openfdd_profile",
            "--root",
            str(root),
            "--conformance",
            "--rule",
            "openfdd.fc1",
            "--output",
            str(output),
            *extra,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def test_actual_cli_selected_runtime_mismatch_refuses_before_report(tmp_path):
    root = selected_root(tmp_path)
    path = root / "packages/sql/openfdd_profile/projection.sql"
    path.write_text(path.read_text() + "\n-- altered selected source\n")
    output = tmp_path / "report.json"
    result = cli(root, output)
    assert result.returncode == 2 and not output.exists()
    assert json.loads(result.stderr)["error"]["code"] == "source_mismatch"


def test_actual_cli_duplicate_case_id_refuses_no_green_report(tmp_path):
    root = selected_root(tmp_path)
    vectors = root / "rules/openfdd/fc1/vectors"
    shutil.copytree(vectors / "fault", vectors / "duplicate-fault")
    output = tmp_path / "report.json"
    result = cli(root, output)
    assert result.returncode == 2 and not output.exists()
    assert json.loads(result.stderr)["error"]["code"] == "duplicate_case"


def test_actual_cli_unknown_profile_selector_refuses(tmp_path):
    output = tmp_path / "report.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "packages.sql.openfdd_profile",
            "--root",
            str(ROOT),
            "--conformance",
            "--rule",
            "no-such-profile.*",
            "--output",
            str(output),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2 and not output.exists()


def test_actual_cli_failed_literal_vector_is_red_and_nonzero(tmp_path):
    root = selected_root(tmp_path)
    path = root / "rules/openfdd/fc1/vectors/fault/expected.json"
    expected = json.loads(path.read_text())
    expected["raw"][0] = not expected["raw"][0]
    path.write_text(json.dumps(expected))
    output = tmp_path / "red.json"
    result = cli(root, output)
    report = json.loads(output.read_text())
    assert result.returncode == 1 and report["passed"] == report["caseCount"] - 1
    assert next(case for case in report["cases"] if case["caseId"] == "fault")["errors"] == ["raw"]


def test_wrong_card_profile_refuses_even_if_path_matches(tmp_path):
    root = selected_root(tmp_path)
    path = root / "rules/openfdd/fc1/card.yaml"
    card = json.loads(path.read_text())
    card["pipeline"]["profile"]["sourceRuleId"] = "FC2"
    path.write_text(json.dumps(card))
    output = tmp_path / "report.json"
    result = cli(root, output)
    assert result.returncode == 2 and not output.exists()
    assert json.loads(result.stderr)["error"]["code"] == "invalid_card"


def test_source_suppression_keeps_unsuppressed_internal_time():
    path = ROOT / "rules/openfdd/fc1/vectors/running-floor-below"
    case = json.loads((path / "case.json").read_text())
    clock, columns = read_csv(path / "input.csv")
    actual = evaluate("openfdd.fc1", clock, columns, case["params"], root=ROOT)
    assert actual["summary"]["faultSeconds"] == 0
    assert actual["sourceExecution"]["internalConfirmedHeldMicroseconds"] == "60000000"
    assert actual["sourceExecution"]["faultMicroseconds"] == "0"


def test_card_units_and_parameter_bounds_cannot_be_rebound(tmp_path):
    for kind in ["role-unit", "parameter-default", "parameter-bound"]:
        root = selected_root(tmp_path / kind)
        path = root / "rules/openfdd/fc1/card.yaml"
        card = json.loads(path.read_text())
        if kind == "role-unit":
            card["roles"]["required"][0]["unit"] = "kPa"
        elif kind == "parameter-default":
            card["parameters"][0]["default"] += 1
        else:
            card["parameters"][0]["max"] += 1
        path.write_text(json.dumps(card))
        output = tmp_path / f"{kind}.json"
        result = cli(root, output)
        assert result.returncode == 2 and not output.exists()
        assert json.loads(result.stderr)["error"]["code"] == "invalid_card"
