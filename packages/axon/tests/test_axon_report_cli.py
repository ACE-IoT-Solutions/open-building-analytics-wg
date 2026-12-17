"""Actual canonical CLI admission/negative-capability checks against the prepared runtime."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "packages/axon"
pytestmark = pytest.mark.skipif(
    not (PACKAGE / "build/library-witness.json").exists(),
    reason="Requires AX workflow prepared runtime/library",
)


@pytest.fixture
def selected(tmp_path):
    target = tmp_path / "selected"
    shutil.copytree(
        PACKAGE,
        target / "packages/axon",
        ignore=shutil.ignore_patterns("build", "lib", "__pycache__", "*.pyc"),
    )
    for name in ("provenance.py", "results.schema.json"):
        out = target / "conformance" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "conformance" / name, out)
    from conformance.schedule_runtime import copy_context

    copy_context(ROOT, target)
    apar_paths = {ROOT / f"rules/apar/r{number:02}/card.yaml" for number in range(1, 29)}
    assert all(path.is_file() for path in apar_paths)
    for path in (ROOT / "rules").rglob("card.yaml"):
        out = target / path.relative_to(ROOT)
        out.parent.mkdir(parents=True, exist_ok=True)
        if path in apar_paths:
            # Whole APAR declarations remain byte-exact to the compiled card witness.
            shutil.copy2(path, out)
            continue
        card = json.loads(path.read_text())
        card["implementations"]["axon"]["status"] = "not_implemented"
        out.write_text(json.dumps(card))
    return target


def call(root, out, pattern="g36.mzvav.*"):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "packages.axon.runner",
            "--root",
            str(root),
            "--rules",
            pattern,
            "--out",
            str(out),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_absent_capability_stays_absent(selected, tmp_path):
    out = tmp_path / "report.json"
    process = call(selected, out)
    assert process.returncode == 0, process.stderr
    assert json.loads(out.read_text())["results"] == []


def test_unknown_implemented_claim_is_red(selected, tmp_path):
    folder = selected / "rules/test/unknown"
    folder.mkdir(parents=True)
    (folder / "card.yaml").write_text(
        json.dumps({"id": "test.unknown", "implementations": {"axon": {"status": "implemented"}}})
    )
    case = folder / "vectors/one/case.json"
    case.parent.mkdir(parents=True)
    case.write_text('{"id":"one"}')
    out = tmp_path / "report.json"
    process = call(selected, out, "test.*")
    assert process.returncode == 1, process.stderr
    rows = json.loads(out.read_text())["results"]
    assert len(rows) == 1 and rows[0]["pass"] is False
    assert rows[0]["ruleId"] == "test.unknown"
    assert "not_implemented" in rows[0]["differences"][0]


def test_different_selected_source_cannot_get_a_fresh_report(selected, tmp_path):
    (selected / "packages/axon/harness/run.py").write_text("unexecuted different source")
    out = tmp_path / "report.json"
    out.write_text("stale success")
    process = call(selected, out)
    assert process.returncode == 2
    assert "source differs" in process.stderr
    assert not out.exists()


def test_extra_selected_source_is_not_an_executed_mirror(selected, tmp_path):
    (selected / "packages/axon/src/extra.axon").write_text("extra: () => false")
    out = tmp_path / "report.json"
    process = call(selected, out)
    assert process.returncode == 2
    assert "source file set differs" in process.stderr
    assert not out.exists()


def test_selected_card_interface_drift_cannot_use_old_compiled_bindings(selected, tmp_path):
    path = selected / "rules/g36.mzvav/fc01/card.yaml"
    card = json.loads(path.read_text())
    card["parameters"][0]["default"] += 1
    path.write_text(json.dumps(card))
    out = tmp_path / "report.json"
    process = call(selected, out)
    assert process.returncode == 2
    assert "metadata drift" in process.stderr
    assert not out.exists()


def test_real_native_failure_exits_nonzero(selected, tmp_path):
    path = selected / "rules/g36.mzvav/fc01/card.yaml"
    card = json.loads(path.read_text())
    card["implementations"]["axon"]["status"] = "implemented"
    path.write_text(json.dumps(card))
    folder = path.parent / "vectors/deliberate-mismatch"
    folder.mkdir(parents=True)
    (folder / "case.json").write_text(
        json.dumps(
            {
                "id": "deliberate-mismatch",
                "params": {"smoothingSeconds": 0, "confirmationSeconds": 0},
                "tolerance": {"absoluteSeconds": 0},
            }
        )
    )
    (folder / "input.csv").write_text(
        "timestamp_utc,discharge_air_static_pressure,discharge_air_static_pressure_setpoint,supply_fan_speed_command,supply_fan_operating_status,zone_group_mode_last_changed_at\n2026-01-01T00:00:00Z,200,250,100,1,0\n2026-01-01T00:01:00Z,200,250,100,1,0\n"
    )
    # Deliberately contradict the hand-known fault:200<250-25 and100>=99-5.
    (folder / "expected.json").write_text(
        json.dumps(
            {
                "raw": [False, False],
                "confirmed": [False, False],
                "summary": {
                    "status": "pass",
                    "reason": None,
                    "activeSeconds": 60,
                    "coveredSeconds": 60,
                    "faultSeconds": 0,
                },
            }
        )
    )
    out = tmp_path / "report.json"
    process = call(selected, out)
    assert process.returncode == 1, process.stderr
    rows = json.loads(out.read_text())["results"]
    assert len(rows) == 1 and rows[0]["pass"] is False
    assert "raw" in rows[0]["differences"]


def test_altered_executing_copy_cannot_borrow_imported_runtime_identity(selected, tmp_path):
    copied = tmp_path / "older-runner.py"
    copied.write_text((PACKAGE / "runner.py").read_text() + "\n# different executing copy\n")
    out = tmp_path / "report.json"
    out.write_text("stale success")
    process = subprocess.run(
        [
            sys.executable,
            str(copied),
            "--root",
            str(selected),
            "--rules",
            "g36.mzvav.*",
            "--out",
            str(out),
        ],
        cwd=ROOT,
        env=dict(os.environ, PYTHONPATH=str(ROOT)),
        capture_output=True,
        text=True,
        check=False,
    )
    assert process.returncode == 2
    assert "Executing Axon report driver differs" in process.stderr
    assert not out.exists()
