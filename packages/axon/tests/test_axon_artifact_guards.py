"""Reject stale actual compiled/source/image artifacts; never mutate the executing package."""

import json
import itertools
import os
import pickle
from pathlib import Path
import shutil
import sys
import subprocess
import tempfile
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.library_guard import verify_image, verify_library, verify_source_mirror  # noqa: E402
from packages.axon.harness import process_capture  # noqa: E402

PACKAGE = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(
    not (PACKAGE / "build/library-witness.json").exists(),
    reason="Requires the AX workflow's prepared owned image and compiled library",
)


@pytest.fixture(autouse=True)
def external_capture_namespace(tmp_path, monkeypatch):
    monkeypatch.setenv("OBA_AXON_CAPTURE_ROOT", str(tmp_path / "real-guard-process-captures"))
    monkeypatch.setattr(process_capture, "_ROOT", None)
    monkeypatch.setattr(process_capture, "_SEQUENCE", itertools.count())


def durable(path: Path, body: bytes) -> None:
    with path.open("xb") as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())


@pytest.fixture
def package(tmp_path):
    target = tmp_path / "package"
    shutil.copytree(
        PACKAGE, target, ignore=shutil.ignore_patterns("build", "lib", "__pycache__", "*.pyc")
    )
    for name in (
        "build/runtime/image-witness.json",
        "build/library-witness.json",
        "lib/xeto/aceiot.oba.xetolib",
    ):
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PACKAGE / name, destination)
    verify_library(target)
    return target


@pytest.mark.parametrize("name", ["src/predicates.axon", "harness/RunLibrary.fan"])
def test_source_or_bootstrap_change_cannot_reuse_compiled_library(package, name):
    source = package / name
    source.write_text(source.read_text() + "\n// changed after compilation\n")
    with pytest.raises(ValueError, match="Stale compiled Axon source/bootstrap"):
        verify_library(package)


def test_changed_library_artifact_is_rejected(package):
    artifact = package / "lib/xeto/aceiot.oba.xetolib"
    artifact.write_bytes(artifact.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="library artifact changed"):
        verify_library(package)


def test_changed_runtime_recipe_is_rejected(package):
    recipe = package / "container/Containerfile"
    recipe.write_text(recipe.read_text() + "\n# changed after image build\n")
    with pytest.raises(ValueError, match="Stale Axon runtime image inputs"):
        verify_image(package)


def test_unexpected_image_name_is_rejected_before_inspection(package):
    path = package / "build/runtime/image-witness.json"
    record = json.loads(path.read_text())
    record["image"] = "unrelated-resource"
    path.write_text(json.dumps(record))
    with pytest.raises(ValueError, match="Unexpected Axon image name"):
        verify_library(package)


def test_changed_actual_image_identity_is_rejected(package):
    path = package / "build/runtime/image-witness.json"
    record = json.loads(path.read_text())
    record["imageId"] = "different-unexecuted-image"
    path.write_text(json.dumps(record))
    with pytest.raises(ValueError, match="runtime image identity changed"):
        verify_library(package)


def test_selected_runtime_source_must_match(tmp_path):
    peer = tmp_path / "packages/axon"
    shutil.copytree(
        PACKAGE,
        peer,
        ignore=shutil.ignore_patterns("build", "lib", "__pycache__", "*.pyc"),
    )
    assert verify_source_mirror(PACKAGE, tmp_path)
    source = peer / "harness/run.py"
    source.write_text(source.read_text() + "\n# unexecuted different source\n")
    with pytest.raises(ValueError, match="Selected Axon runtime source differs"):
        verify_source_mirror(PACKAGE, tmp_path)


def test_changed_selected_card_cannot_reuse_compiled_bindings(package, tmp_path):
    from packages.axon.harness.run import REPOSITORY, RULES

    repository = REPOSITORY
    # Isolated local runs pass their input repository through this environment variable.
    if not (repository / "rules").exists():
        pytest.skip("Selected card repository must be provided via OBA_REPOSITORY_ROOT")
    selected = tmp_path / "selected"
    for folder, _ in RULES.values():
        target = selected / "rules" / folder / "card.yaml"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repository / "rules" / folder / "card.yaml", target)
    card_path = selected / "rules/g36.mzvav/fc01/card.yaml"
    card = json.loads(card_path.read_text())
    card["parameters"][0]["default"] += 1
    card_path.write_text(json.dumps(card))
    with pytest.raises(ValueError, match="card/source metadata drift"):
        verify_library(package, selected, isolated_inputs=True)


def test_input_only_repository_is_not_a_runtime_source_mirror(tmp_path):
    with pytest.raises(ValueError, match="runtime source is unavailable"):
        verify_source_mirror(PACKAGE, tmp_path)


def test_extra_selected_runtime_file_is_rejected(tmp_path):
    peer = tmp_path / "packages/axon"
    shutil.copytree(
        PACKAGE, peer, ignore=shutil.ignore_patterns("build", "lib", "__pycache__", "*.pyc")
    )
    (peer / "src/unexecuted-extra.axon").write_text("extra: () => false\n")
    with pytest.raises(ValueError, match="source file set differs"):
        verify_source_mirror(PACKAGE, tmp_path)


def test_source_changed_after_actual_native_execution_is_rejected(package, monkeypatch):
    from packages.axon.harness import run as runner

    real_run = subprocess.run
    evaluated = []
    with tempfile.TemporaryDirectory(prefix="oba-axon-post-", dir="/tmp") as temporary:
        root = Path(temporary).resolve()
        copied = root / "packages/axon"
        shutil.copytree(package, copied)
        monkeypatch.setattr(runner, "ROOT", root)
        monkeypatch.setattr(runner, "ARTIFACTS", copied / "build")

        def change_after_execution(command: list[str], *args: Any, **kwargs: Any):
            result = real_run(command, *args, **kwargs)
            if command[:2] == ["podman", "run"]:
                raw = root / "actual-echo-process"
                raw.mkdir()
                # Original text=True subprocess actual: retain it before marker checks/source mutation.
                durable(raw / "actual.pickle", pickle.dumps(result, protocol=5))
                durable(raw / "stdout.text.utf8", result.stdout.encode("utf-8"))
                durable(raw / "stderr.text.utf8", result.stderr.encode("utf-8"))
                durable(
                    raw / "exit.json",
                    (
                        json.dumps(
                            {
                                "returncode": result.returncode,
                                "streamScope": "Original decoded text=True actual, UTF8 serialized; not predecode bytes",
                            }
                        )
                        + "\n"
                    ).encode(),
                )
                evaluated.append(result.returncode == 0 and "OBA_END" in result.stdout)
                source = copied / "src/predicates.axon"
                source.write_text(source.read_text() + "\n// changed after execution\n")
            return result

        monkeypatch.setattr(subprocess, "run", change_after_execution)
        script = 'echo("OBA_BEGIN"); print([], {json}); echo("OBA_END")'
        with pytest.raises(ValueError, match="Stale compiled Axon source/bootstrap"):
            runner.execute_script(script, "post-source-change", library=True)
        assert evaluated == [True]
