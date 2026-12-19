"""Raw first subprocess observations for maintained offline Axon manufacturing."""

import hashlib
import io
import itertools
import json
import os
from pathlib import Path
import pickle
import subprocess
import shutil
import stat
import sys
from typing import Any

_PACKAGE = Path(__file__).resolve().parents[1]
_SEQUENCE = itertools.count()
_ROOT: Path | None = None
_OWNER = "io.openbuildinganalytics.task"


def _root() -> Path:
    global _ROOT
    proposed = Path(
        os.environ.get(
            "OBA_AXON_CAPTURE_ROOT", str(_PACKAGE / "build" / f"raw-process-{os.getpid()}")
        )
    )
    _validate_destination(proposed)
    if _ROOT is None:
        proposed.mkdir(parents=True, exist_ok=False, mode=0o700)
        proposed.chmod(0o700)
        _ROOT = proposed
    if proposed != _ROOT:
        raise ValueError("Raw process namespace changed during one factory")
    return _ROOT


def _validate_destination(proposed: Path) -> None:
    # The module's resolved package location supplies the physical repository.
    repository = _PACKAGE.parents[1]
    build_anchor = _PACKAGE / "build"  # Deliberately do not resolve this owned anchor.
    lexical = Path(os.path.abspath(proposed))
    resolved = lexical.resolve()
    if not resolved.is_relative_to(repository):
        return
    if (
        build_anchor.is_symlink()
        or not lexical.is_relative_to(build_anchor)
        or not resolved.is_relative_to(build_anchor)
    ):
        raise ValueError("Private process captures must stay outside maintained repository source")


def _write(path: Path, body: bytes) -> None:
    with path.open("xb") as stream:
        path.chmod(0o600)
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())


def _json(path: Path, value: Any) -> None:
    _write(path, (json.dumps(value, indent=2) + "\n").encode())


def _text(raw: bytes, encoding: str) -> str:
    with io.TextIOWrapper(io.BytesIO(raw), encoding=encoding, newline=None) as stream:
        return stream.read()


def run(
    argv: list[str],
    *,
    label: str,
    capture_output: bool = False,
    text: bool = False,
    check: bool = False,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[Any]:
    """Preserve selected run options; raw bytes/exception precede decode and checks."""
    root = _root()
    out = root / f"{next(_SEQUENCE):03d}-{label}"
    out.mkdir(mode=0o700)
    private = out / "private"
    private.mkdir(mode=0o700)
    environment = (json.dumps(dict(os.environ), indent=2) + "\n").encode()
    _write(private / "inherited-environment.json", environment)
    _json(
        out / "command.json",
        {
            "argv": list(argv),
            "cwd": os.getcwd(),
            "timeout": timeout,
            "capture_output": capture_output,
            "text": text,
            "check": check,
            "environmentScope": "Inherited parent mapping snapshot; not a child/container getenv observation",
            "environmentPrivateReference": {
                "path": str(private / "inherited-environment.json"),
                "sha256": hashlib.sha256(environment).hexdigest(),
                "bytes": len(environment),
                "mode": "0600",
                "parentMode": "0700",
            },
        },
    )
    primary = None
    paths = [
        Path(__file__),
        _PACKAGE / "harness/library_guard.py",
        _PACKAGE / "harness/build_lib.py",
        _PACKAGE / "fantom/runtime.py",
        Path(sys.executable),
    ]
    tool = shutil.which(str(argv[0]))
    paths.append(Path(tool) if tool else Path(str(argv[0])))
    before = _snapshot(paths)
    _json(out / "before-source-tool.json", before)
    try:
        if before["errors"]:
            raise ValueError("Raw process source/tool pre-custody is unreadable")
        return _execute(out, argv, capture_output, text, check, timeout)
    except BaseException as error:
        primary = error
        try:
            _write(out / "primary-error.pickle", pickle.dumps(error, protocol=5))
        except BaseException:
            pass  # An existing primary failure must survive failure of its extra diagnostic copy.
        raise
    finally:
        after = _snapshot(paths)
        try:
            _json(out / "after-source-tool.json", after)
            if before != after or before["errors"] or after["errors"]:
                raise ValueError("Raw process source/tool custody differs or is unreadable")
        except BaseException as collector_error:
            try:
                _write(out / "custody-error.pickle", pickle.dumps(collector_error, protocol=5))
            except BaseException:
                if primary is None:
                    raise collector_error
            if primary is None:
                raise


def _snapshot(paths: list[Path]) -> dict[str, Any]:
    rows, errors = [], []
    for path in paths:
        try:
            info = path.lstat()
            resolved = path.resolve(strict=True)
            rows.append(
                {
                    "path": str(path),
                    "resolved": str(resolved),
                    "mode": stat.S_IMODE(info.st_mode),
                    "symlink": os.readlink(path) if path.is_symlink() else None,
                    "sha256": hashlib.sha256(resolved.read_bytes()).hexdigest(),
                }
            )
        except BaseException as error:
            errors.append({"path": str(path), "class": type(error).__qualname__})
    return {"rows": rows, "errors": errors}


def _execute(
    out: Path, argv: list[str], capture_output: bool, text: bool, check: bool, timeout: float | None
) -> subprocess.CompletedProcess[Any]:
    actual, failure = None, None
    encoding: Any = None
    try:
        if text:
            # Preserve CPython warning/error timing before any target is spawned.
            encoding = getattr(subprocess, "_text_encoding")()
        # Binary pipes retain the bytes that text=True would otherwise normalize.
        actual = subprocess.run(argv, capture_output=True, check=False, timeout=timeout)
    except BaseException as error:
        failure = error
    stdout = actual.stdout if actual is not None else getattr(failure, "output", None) or b""
    stderr = actual.stderr if actual is not None else getattr(failure, "stderr", None) or b""
    capture_errors: list[BaseException] = []
    records = [
        lambda: _write(out / "stdout", stdout),
        lambda: _write(out / "stderr", stderr),
        lambda: _write(
            out / "opaque.pickle", pickle.dumps({"actual": actual, "error": failure}, protocol=5)
        ),
        lambda: _json(
            out / "exit.json",
            {
                "returncode": None if actual is None else actual.returncode,
                "failureClass": None if failure is None else type(failure).__qualname__,
                "timedOut": isinstance(failure, subprocess.TimeoutExpired),
            },
        ),
    ]
    for record in records:
        try:
            record()
        except BaseException as error:
            capture_errors.append(error)
    if not capture_output:
        # Emit both inherited streams independently; diagnostic IO cannot replace a real process error.
        for stream, body in [(sys.stdout.buffer, stdout), (sys.stderr.buffer, stderr)]:
            try:
                stream.write(body)
                stream.flush()
            except BaseException as error:
                capture_errors.append(error)
    if capture_errors:
        try:
            _write(out / "capture-errors.pickle", pickle.dumps(capture_errors, protocol=5))
        except BaseException as error:
            capture_errors.append(error)
    if failure is not None:
        if isinstance(failure, subprocess.TimeoutExpired) and not capture_output:
            failure.output = None
            failure.stderr = None
        raise failure
    if capture_errors:
        raise capture_errors[0]
    if actual is None:
        raise AssertionError("Subprocess completed without a result or an error")
    result: subprocess.CompletedProcess[Any] = subprocess.CompletedProcess(
        actual.args, actual.returncode
    )
    result.stdout = (_text(stdout, encoding) if text else stdout) if capture_output else None
    result.stderr = (_text(stderr, encoding) if text else stderr) if capture_output else None
    if check:
        result.check_returncode()
    return result


def identity(label: str) -> tuple[str, str]:
    root = _root()
    suffix = hashlib.sha256(str(root).encode()).hexdigest()[:12]
    return f"oba-axon-{label}-{suffix}", root.name + ":" + label


def _listing(podman: str, name: str, label: str) -> list[dict[str, Any]]:
    actual = run(
        [podman, "ps", "--all", "--format=json", "--filter", "name=^" + name + "$"],
        label=label,
        capture_output=True,
        check=True,
    )
    rows = json.loads(actual.stdout)
    if not isinstance(rows, list):
        raise ValueError("Owned container listing is not an array")
    return rows


def cleanup(podman: str, name: str, owner: str, image: str) -> None:
    """Stop/remove only an independently inspected matching name/label/image ID."""
    if not _listing(podman, name, "cleanup-list"):
        return
    try:
        actual = run(
            [podman, "container", "inspect", name],
            label="cleanup-inspect",
            capture_output=True,
            check=True,
        )
    except subprocess.CalledProcessError as inspect_error:
        # --rm can remove this owned process after the first listing.
        # Only a new successful empty listing establishes absence.
        try:
            remaining = _listing(podman, name, "cleanup-confirm-absence")
        except BaseException as confirmation_error:
            raise inspect_error from confirmation_error
        if not remaining:
            return
        raise
    rows = json.loads(actual.stdout)
    if len(rows) != 1:
        raise ValueError("Owned cleanup inspection membership differs")
    row = rows[0]
    if (
        row["Name"].lstrip("/") != name
        or row["Config"].get("Labels", {}).get(_OWNER) != owner
        or row["Image"].removeprefix("sha256:") != image.removeprefix("sha256:")
    ):
        raise ValueError("Refusing cleanup of a foreign container")
    identifier = row["Id"]
    run(
        [podman, "stop", "--time", "1", identifier],
        label="cleanup-stop",
        capture_output=True,
        check=False,
    )
    # --rm may already have removed the stopped instance.
    if _listing(podman, name, "cleanup-after-stop"):
        run([podman, "rm", identifier], label="cleanup-remove", capture_output=True, check=True)
    if _listing(podman, name, "cleanup-final"):
        raise ValueError("Owned container remains after cleanup")


def run_container(
    argv: list[str],
    *,
    label: str,
    image: str,
    capture_output: bool = False,
    text: bool = False,
    check: bool = False,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[Any]:
    """Add unique ownership and preflight/cleanup around the maintained command."""
    argv = list(argv)
    podman = argv[0]
    name, owner = identity(label)
    position = argv.index("--name")
    argv[position + 1] = name
    argv[position + 2 : position + 2] = ["--label", _OWNER + "=" + owner]
    if _listing(podman, name, "before-container-list"):
        raise ValueError("Fresh owned container name is already in use")
    failure = None
    try:
        return run(
            argv,
            label=label,
            capture_output=capture_output,
            text=text,
            check=check,
            timeout=timeout,
        )
    except BaseException as error:
        failure = error
        raise
    finally:
        try:
            cleanup(podman, name, owner, image)
        except BaseException as cleanup_error:
            try:
                root = _root()
                _write(
                    root / f"cleanup-error-{next(_SEQUENCE):03d}.pickle",
                    pickle.dumps(cleanup_error, protocol=5),
                )
            except BaseException:
                if failure is None:
                    raise cleanup_error
            if failure is None:
                raise
