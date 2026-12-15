"""Release I/O: immutable logs, source inventories and reproducible archives."""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def run(command: list[str], cwd: Path, logs: Path, label: str, **kwargs) -> None:
    logs.mkdir(parents=True, exist_ok=True)
    # Exclusive creation preserves even the first failing invocation.
    with (logs / f"{label}.log").open("x") as stream:
        subprocess.run(
            command, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT, check=True, **kwargs
        )


def tracked(root: Path, *paths: str) -> list[Path]:
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", *paths], cwd=root)
    return sorted(root / name.decode() for name in raw.split(b"\0") if name)


def inventory(root: Path, files: list[Path]) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): sha(p) for p in files if p.is_file()}


def archive(root: Path, files: list[Path], destination: Path, prefix: str) -> None:
    """Only explicit regular source files, canonical metadata, stable gzip timestamp."""
    with (
        destination.open("xb") as raw,
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz,
    ):
        with tarfile.open(fileobj=gz, mode="w") as output:
            for path in sorted(set(files)):
                if path.is_symlink() or not path.is_file():
                    raise ValueError(f"Not a regular release member: {path}")
                info = output.gettarinfo(path, arcname=f"{prefix}/{path.relative_to(root)}")
                info.uid = info.gid = info.mtime = 0
                info.uname = info.gname = ""
                with path.open("rb") as source:
                    output.addfile(info, source)


def extract(artifact: Path, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=False)
    with tarfile.open(artifact) as package:
        package.extractall(destination, filter="data")
    roots = list(destination.iterdir())
    if len(roots) != 1 or not roots[0].is_dir():
        raise ValueError("Release archive needs exactly one root directory")
    return roots[0]


def zip_files(root: Path, files: list[Path], destination: Path) -> None:
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as output:
        for path in sorted(set(files)):
            info = zipfile.ZipInfo(path.relative_to(root).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            output.writestr(info, path.read_bytes())
