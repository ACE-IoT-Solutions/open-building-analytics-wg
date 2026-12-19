"""Mocked process metadata controls: no process, Podman, codec or rule invocation."""

from dataclasses import dataclass, field
import hashlib
import itertools
import json
from pathlib import Path
import pickle
import stat
import subprocess
from typing import Any

import pytest

from packages.axon.harness import library_guard, process_capture as capture


@dataclass
class FakeProcess:
    root: Path
    tool: Path
    responses: list[Any] = field(default_factory=list)
    calls: list[list[str]] = field(default_factory=list)

    def run(self, argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        self.calls.append(list(argv))
        assert kwargs == {"capture_output": True, "check": False, "timeout": kwargs["timeout"]}
        if not self.responses:
            raise AssertionError("Unexpected underlying process call; real subprocess is forbidden")
        response = self.responses.pop(0)
        if isinstance(response, BaseException):
            raise response
        code, stdout, stderr = response
        return subprocess.CompletedProcess(argv, code, stdout, stderr)


@pytest.fixture
def fake(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeProcess:
    tool = tmp_path / "readable-mock-tool"
    tool.write_bytes(b"metadata fixture; not executable\n")
    tool.chmod(0o644)
    state = FakeProcess(tmp_path / "external-captures", tool)
    monkeypatch.setenv("OBA_AXON_CAPTURE_ROOT", str(state.root))
    monkeypatch.setattr(capture, "_ROOT", None)
    monkeypatch.setattr(capture, "_SEQUENCE", itertools.count())
    monkeypatch.setattr(capture.subprocess, "run", state.run)
    monkeypatch.setattr(capture.subprocess, "_text_encoding", lambda: "utf-8")
    return state


def test_startup_error_is_durable_and_identical(fake: FakeProcess):
    original = FileNotFoundError(2, "synthetic startup failure", str(fake.tool))
    fake.responses.append(original)
    with pytest.raises(FileNotFoundError) as actual:
        capture.run([str(fake.tool)], label="startup", capture_output=True)
    assert actual.value is original
    out = fake.root / "000-startup"
    saved = pickle.loads((out / "opaque.pickle").read_bytes())
    assert type(saved["error"]) is FileNotFoundError
    assert saved["error"].args == original.args
    assert saved["error"].filename == original.filename
    assert (out / "stdout").read_bytes() == (out / "stderr").read_bytes() == b""
    assert (out / "after-source-tool.json").exists()


def test_nonzero_check_decodes_only_after_raw(fake: FakeProcess):
    fake.responses.append((7, b"raw\r\n", b"err\n"))
    with pytest.raises(subprocess.CalledProcessError) as error:
        capture.run([str(fake.tool)], label="checked", capture_output=True, text=True, check=True)
    assert (error.value.returncode, error.value.stdout, error.value.stderr) == (7, "raw\n", "err\n")
    out = fake.root / "000-checked"
    assert (out / "stdout").read_bytes() == b"raw\r\n"
    assert json.loads((out / "exit.json").read_bytes())["returncode"] == 7


def test_nonzero_without_check_returns_binary_result(fake: FakeProcess):
    fake.responses.append((7, b"x", b"y"))
    result = capture.run([str(fake.tool)], label="unchecked", capture_output=True)
    assert (result.returncode, result.stdout, result.stderr) == (7, b"x", b"y")


def owned_row(name: str, owner: str, image: str = "owned-image") -> dict[str, Any]:
    return {
        "Name": "/" + name,
        "Id": "owned-id",
        "Image": "sha256:" + image,
        "Config": {"Labels": {"io.openbuildinganalytics.task": owner}},
    }


def response(value: Any, code: int = 0) -> tuple[int, bytes, bytes]:
    return code, json.dumps(value).encode(), b""


def test_timeout_keeps_identity_and_cleans_inspected_id(fake: FakeProcess):
    name, owner = capture.identity("compile")
    original = subprocess.TimeoutExpired([str(fake.tool)], 180, output=b"partial", stderr=b"diag")
    fake.responses.extend(
        [
            response([]),
            original,
            response([{}]),
            response([owned_row(name, owner)]),
            (0, b"stopped", b""),
            response([]),
            response([]),
        ]
    )
    with pytest.raises(subprocess.TimeoutExpired) as error:
        capture.run_container(
            [str(fake.tool), "run", "--name", "old-name", "owned-image"],
            label="compile",
            image="owned-image",
            capture_output=True,
            text=True,
            timeout=180,
        )
    assert error.value is original
    assert error.value.output == b"partial"
    assert fake.calls[4] == [str(fake.tool), "stop", "--time", "1", "owned-id"]
    assert not any("rm" in argv for argv in fake.calls)
    assert (fake.root / "001-compile/stdout").read_bytes() == b"partial"


def test_invalid_json_is_seen_only_after_raw(fake: FakeProcess, tmp_path: Path):
    package = tmp_path / "image-fixture"
    for name in [
        "container/Containerfile",
        "container/runtime.json",
        "container/build.py",
        "container/cache.py",
    ]:
        path = package / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"synthetic recipe")
    (package / "build/runtime").mkdir(parents=True)
    (package / "build/runtime/image-witness.json").write_text(
        json.dumps(
            {
                "inputsDigest": library_guard.image_inputs(package),
                "image": library_guard.IMAGE,
                "imageId": "synthetic-image",
            }
        )
    )
    fake.responses.append((0, b"{bad", b""))
    # The maintained seam spells podman; resolve that mock name to a readable fake file.
    from unittest.mock import patch

    with patch.object(capture.shutil, "which", return_value=str(fake.tool)):
        with pytest.raises(json.JSONDecodeError):
            library_guard.verify_image(package)
    out = fake.root / "000-image-inspect"
    assert (out / "stdout").read_bytes() == b"{bad"
    assert (out / "opaque.pickle").exists() and (out / "exit.json").exists()
    assert not (package / "build/library-witness.json").exists()


def test_owned_cleanup_uses_only_inspected_id(fake: FakeProcess):
    name, owner = "owned-task", "owned-label"
    fake.responses.extend(
        [
            response([{}]),
            response([owned_row(name, owner)]),
            (0, b"stop", b""),
            response([{}]),
            (0, b"rm", b""),
            response([]),
        ]
    )
    capture.cleanup(str(fake.tool), name, owner, "owned-image")
    assert fake.calls[2] == [str(fake.tool), "stop", "--time", "1", "owned-id"]
    assert fake.calls[4] == [str(fake.tool), "rm", "owned-id"]


@pytest.mark.parametrize("mismatch", ["name", "image", "label"])
def test_foreign_cleanup_never_stops_or_removes(fake: FakeProcess, mismatch: str):
    row = owned_row("owned-task", "owned-label")
    if mismatch == "name":
        row["Name"] = "/foreign-task"
    elif mismatch == "image":
        row["Image"] = "sha256:foreign-image"
    else:
        row["Config"]["Labels"]["io.openbuildinganalytics.task"] = "foreign-label"
    fake.responses.extend([response([{}]), response([row])])
    with pytest.raises(ValueError, match="foreign container"):
        capture.cleanup(str(fake.tool), "owned-task", "owned-label", "owned-image")
    assert not any("stop" in argv or "rm" in argv for argv in fake.calls)


def test_environment_values_stay_private(fake: FakeProcess, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("OBA_TEST_PRIVATE_SENTINEL", "metadata-test-sentinel")
    fake.responses.append((0, b"", b""))
    capture.run([str(fake.tool)], label="privacy", capture_output=True)
    out = fake.root / "000-privacy"
    command = json.loads((out / "command.json").read_bytes())
    ref = command["environmentPrivateReference"]
    private = Path(ref["path"])
    assert stat.S_IMODE(private.stat().st_mode) == 0o600
    assert stat.S_IMODE(private.parent.stat().st_mode) == 0o700
    assert hashlib.sha256(private.read_bytes()).hexdigest() == ref["sha256"]
    assert "metadata-test-sentinel" not in (out / "command.json").read_text()
    assert "not a child/container getenv observation" in command["environmentScope"]


@pytest.mark.parametrize("kind", ["startup", "timeout"])
def test_process_error_survives_record_failure(
    fake: FakeProcess, monkeypatch: pytest.MonkeyPatch, kind: str
):
    original = (
        FileNotFoundError(2, "synthetic")
        if kind == "startup"
        else subprocess.TimeoutExpired([str(fake.tool)], 180)
    )
    fake.responses.append(original)
    real = capture._write
    attempted = []

    def fail_one(path: Path, body: bytes) -> None:
        attempted.append(path.name)
        if path.name == "stdout":
            raise OSError("synthetic capture storage failure")
        real(path, body)

    monkeypatch.setattr(capture, "_write", fail_one)
    with pytest.raises(type(original)) as error:
        capture.run(
            [str(fake.tool)],
            label="storage",
            capture_output=True,
            timeout=180 if kind == "timeout" else None,
        )
    assert error.value is original
    assert {"stdout", "stderr", "opaque.pickle", "exit.json", "after-source-tool.json"} <= set(
        attempted
    )


def test_first_capture_error_wins_without_process_error(
    fake: FakeProcess, monkeypatch: pytest.MonkeyPatch
):
    fake.responses.append((0, b"x", b"y"))
    original = OSError("first capture error")
    real = capture._write

    def fail_one(path: Path, body: bytes) -> None:
        if path.name == "stdout":
            raise original
        real(path, body)

    monkeypatch.setattr(capture, "_write", fail_one)
    with pytest.raises(OSError) as error:
        capture.run([str(fake.tool)], label="capture", capture_output=True)
    assert error.value is original
    assert (fake.root / "000-capture/exit.json").exists()


@pytest.mark.parametrize("confirmation", ["empty", "present", "failure"])
def test_inspect_race_requires_confirmed_absence(
    fake: FakeProcess, confirmation: str, monkeypatch: pytest.MonkeyPatch
):
    inspect_command = [str(fake.tool), "container", "inspect", "owned-task"]
    original = subprocess.CalledProcessError(125, inspect_command, output=b"", stderr=b"gone")
    real_check = subprocess.CompletedProcess.check_returncode

    def checked(result: subprocess.CompletedProcess[Any]) -> None:
        if result.args == inspect_command:
            raise original
        real_check(result)

    monkeypatch.setattr(subprocess.CompletedProcess, "check_returncode", checked)
    fake.responses.extend([response([{}]), (125, b"", b"gone")])
    if confirmation == "empty":
        fake.responses.append(response([]))
        capture.cleanup(str(fake.tool), "owned-task", "owned-label", "owned-image")
    else:
        fake.responses.append(
            response([{}]) if confirmation == "present" else (125, b"", b"cannot-list")
        )
        with pytest.raises(subprocess.CalledProcessError) as error:
            capture.cleanup(str(fake.tool), "owned-task", "owned-label", "owned-image")
        assert error.value is original
        assert error.value.cmd == inspect_command
    assert not any("stop" in argv or "rm" in argv for argv in fake.calls)


def test_encoding_error_precedes_any_underlying_process(
    fake: FakeProcess, monkeypatch: pytest.MonkeyPatch
):
    original = EncodingWarning("synthetic encoding preflight")

    def preflight() -> str:
        raise original

    monkeypatch.setattr(capture.subprocess, "_text_encoding", preflight)
    with pytest.raises(EncodingWarning) as error:
        capture.run([str(fake.tool)], label="encoding", capture_output=True, text=True)
    assert error.value is original and fake.calls == []
    out = fake.root / "000-encoding"
    assert json.loads((out / "exit.json").read_bytes())["failureClass"] == "EncodingWarning"
    assert (out / "opaque.pickle").exists() and (out / "after-source-tool.json").exists()


@pytest.mark.parametrize("alias", [False, True])
def test_invalid_capture_destination_writes_nothing(
    fake: FakeProcess, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, alias: bool
):
    repository = tmp_path / "repo"
    package = repository / "packages/axon"
    package.mkdir(parents=True)
    source = repository / "source"
    source.mkdir()
    if alias:
        (package / "build").symlink_to(source, target_is_directory=True)
        destination = package / "build/private-capture"
    else:
        destination = package / "unignored-private-capture"
    monkeypatch.setattr(capture, "_PACKAGE", package)
    monkeypatch.setenv("OBA_AXON_CAPTURE_ROOT", str(destination))
    attempted = []
    real_mkdir, real_write = Path.mkdir, capture._write

    def mkdir(path: Path, *args: Any, **kwargs: Any) -> None:
        if path == destination or path.is_relative_to(destination):
            attempted.append(("mkdir", path))
        real_mkdir(path, *args, **kwargs)

    def write(path: Path, body: bytes) -> None:
        attempted.append(("write", path))
        real_write(path, body)

    monkeypatch.setattr(Path, "mkdir", mkdir)
    monkeypatch.setattr(capture, "_write", write)
    with pytest.raises(ValueError, match="outside maintained repository source"):
        capture.run([str(fake.tool)], label="invalid-root", capture_output=True)
    assert attempted == []
    assert not destination.exists() and not (source / "private-capture").exists()
    assert capture._ROOT is None and fake.calls == []


@pytest.mark.parametrize("external", [False, True])
def test_allowed_capture_destinations(
    fake: FakeProcess, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, external: bool
):
    package = tmp_path / "repo/packages/axon"
    package.mkdir(parents=True)
    monkeypatch.setattr(capture, "_PACKAGE", package)
    if not external:
        monkeypatch.delenv("OBA_AXON_CAPTURE_ROOT")
    path = capture._root()
    assert path.is_dir()
    assert path.is_relative_to(package / "build") if not external else path == fake.root


def test_build_factory_nonzero_remains_checked_process_error(
    fake: FakeProcess, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    from packages.axon.harness import build_lib

    package = tmp_path / "synthetic-factory-input"
    artifact = package / "lib/xeto/aceiot.oba.xetolib"
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"synthetic old artifact; not executable")
    monkeypatch.setattr(build_lib, "PACKAGE", package)
    monkeypatch.setattr(build_lib, "verify_image", lambda _: {"imageId": "owned-image"})
    fake.responses.extend(
        [response([]), (7, b"synthetic compiler failure", b"diagnostic"), response([])]
    )
    from unittest.mock import patch

    with patch.object(capture.shutil, "which", return_value=str(fake.tool)):
        with pytest.raises(subprocess.CalledProcessError) as error:
            build_lib.main()
    assert error.value.returncode == 7
    assert (fake.root / "001-xeto-build/stdout").read_bytes() == b"synthetic compiler failure"
    assert not (package / "build/library-witness.json").exists()


def test_fantom_factory_keeps_decoded_logs_and_nonzero_guard(
    fake: FakeProcess, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    from packages.axon.fantom import runtime

    package = tmp_path / "synthetic-fantom-input"
    work = package / "build/work"
    work.mkdir(parents=True)
    monkeypatch.setattr(runtime, "PACKAGE", package)
    monkeypatch.setattr(runtime, "BUILD", package / "build/fantom")
    monkeypatch.setattr(runtime, "verify_image", lambda _: {"imageId": "owned-image"})
    fake.responses.extend([response([]), (7, b"compiler\r\n", b"diagnostic\r\n"), response([])])
    from unittest.mock import patch

    with patch.object(capture.shutil, "which", return_value=str(fake.tool)):
        with pytest.raises(RuntimeError, match="compiler"):
            runtime.run(work, ["/work/build.fan"], "build")
    assert (package / "build/fantom/build-stdout.log").read_bytes() == b"compiler\n"
    assert (fake.root / "001-build/stdout").read_bytes() == b"compiler\r\n"
