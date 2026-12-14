"""Real compiled-pod guard regressions; no FDD math or mocked numerical execution."""

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pytest
from packages.axon.fantom import guard  # noqa: E402
from packages.axon.harness.library_guard import maintained_files  # noqa: E402


@pytest.fixture
def copied_pod(tmp_path, monkeypatch):
    original = guard.PACKAGE
    target = tmp_path / "packages/axon"
    assert guard.ARTIFACT.exists(), "Build the actual Fantom pod before its guard tests"
    for relative, source in maintained_files(original).items():
        path = target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, path)
    for relative in [
        "lib/xeto/aceiot.oba.xetolib",
        "build/fantom/work/lib/fan/aceiotOba.pod",
        "build/fantom/pod-witness.json",
    ]:
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original / relative, destination)
    record = json.loads((target / "build/fantom/pod-witness.json").read_text())
    monkeypatch.setattr(guard, "PACKAGE", target)
    monkeypatch.setattr(guard, "ROOT", tmp_path)
    monkeypatch.setattr(guard, "ARTIFACT", target / "build/fantom/work/lib/fan/aceiotOba.pod")
    monkeypatch.setattr(guard, "WITNESS", target / "build/fantom/pod-witness.json")
    # Existing Xeto/image guards are separately executed by every real pod build/check.
    monkeypatch.setattr(guard, "verify_library", lambda *args: record["image"])
    guard.verify_pod()
    return target


def test_pod_guard_rejects_changed_executable_source(copied_pod):
    path = copied_pod / "fantom/fan/ObaSession.fan"
    path.write_text(path.read_text() + "\n// changed\n")
    with pytest.raises(ValueError, match="Stale compiled Fantom source"):
        guard.verify_pod()


def test_pod_guard_rejects_extra_maintained_source(copied_pod):
    (copied_pod / "fantom/fan/Extra.fan").write_text("class Extra {}")
    with pytest.raises(ValueError, match="Stale compiled Fantom source"):
        guard.verify_pod()


def test_pod_guard_rejects_changed_compiled_bytes(copied_pod):
    path = guard.ARTIFACT
    path.write_bytes(path.read_bytes() + b"different")
    with pytest.raises(ValueError, match="pod or runtime identity changed"):
        guard.verify_pod()


def test_pod_guard_checks_actual_source_archive_without_witness(copied_pod):
    path = copied_pod / "fantom/fan/Main.fan"
    path.write_text(path.read_text() + "\n// modified\n")
    with pytest.raises(ValueError, match="Pod source differs"):
        guard.archive_contents(guard.ARTIFACT)


def test_pod_guard_checks_bundled_xeto_without_witness(copied_pod):
    path = copied_pod / "lib/xeto/aceiot.oba.xetolib"
    path.write_bytes(path.read_bytes() + b"different")
    with pytest.raises(ValueError, match="Bundled Xeto archive differs"):
        guard.archive_contents(guard.ARTIFACT)
