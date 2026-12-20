"""Retain generated proof inputs needed by later independent parity checks."""

import hashlib
from pathlib import Path
import tempfile


def owned_output(root, language, relative):
    path = root / relative
    build = root / "packages" / language / "build"
    if not path.resolve().is_relative_to(build.resolve()) or not build.resolve().is_relative_to(
        root.resolve()
    ):
        raise ValueError("Evidence artifacts must belong to this language's build directory")
    return path


def store(root, language):
    path = root / ".conformance-artifacts" / language
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Evidence artifact store is outside the checkout")
    return path


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def atomic_copy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("wb", dir=destination.parent, delete=False) as handle:
        temporary = Path(handle.name)
        with source.open("rb") as reader:
            while data := reader.read(1024 * 1024):
                handle.write(data)
    try:
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def snapshot(root, language, requested):
    recorded = {}
    for relative in requested:
        path = owned_output(root, language, relative)
        members = sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path]
        if not members or any(not p.is_file() for p in members):
            raise ValueError(f"Native producer omitted required artifact: {relative}")
        for member in members:
            name = member.relative_to(root).as_posix()
            owned_output(root, language, name)
            digest = sha(member)
            destination = store(root, language) / digest
            if not destination.is_file() or sha(destination) != digest:
                atomic_copy(member, destination)
            recorded[name] = digest
    return recorded


def restore(root, language, requested, recorded):
    if not requested:
        return not recorded
    if not recorded:
        return False
    allowed = [owned_output(root, language, name) for name in requested]
    copies = []
    covered = set()
    for relative, digest in recorded.items():
        destination = owned_output(root, language, relative)
        matches = [
            i
            for i, prefix in enumerate(allowed)
            if destination == prefix or destination.is_relative_to(prefix)
        ]
        if not matches:
            return False
        covered.update(matches)
        if destination.is_file() and sha(destination) == digest:
            continue
        source = store(root, language) / digest
        if not source.is_file() or sha(source) != digest:
            return False
        copies.append((source, destination))
    if len(covered) != len(allowed):
        return False
    # Validate all stored bytes before materializing anything. Never delete extras.
    for source, destination in copies:
        atomic_copy(source, destination)
    return True
