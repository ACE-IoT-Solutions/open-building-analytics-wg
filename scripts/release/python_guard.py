"""Prove complete Python artifact payload equivalence to a fresh current-source build."""

from pathlib import Path
import tarfile
import zipfile

from scripts.release.common import extract, run, sha


def build_reference(root: Path, out: Path) -> tuple[Path, Path]:
    """Build only: no fixture execution, install or production-source mutation."""
    out.mkdir(parents=True, exist_ok=False)
    run(
        ["uv", "build", "--sdist", "--out-dir", str(out), str(root / "packages/python")],
        out,
        out / "logs",
        "current-sdist",
    )
    sdist = next(out.glob("*.tar.gz"))
    source = extract(sdist, out / "extracted")
    run(
        ["uv", "build", "--wheel", "--out-dir", str(out), str(source)],
        out,
        out / "logs",
        "current-wheel-from-sdist",
    )
    return next(out.glob("*.whl")), sdist


def wheel_payload(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        members = [m for m in archive.infolist() if not m.is_dir()]
        if len({m.filename for m in members}) != len(members):
            raise ValueError("Duplicate wheel member")
        return {m.filename: archive.read(m) for m in members}


def sdist_payload(path: Path) -> dict[str, bytes]:
    with tarfile.open(path) as archive:
        result = {}
        prefixes = set()
        for member in archive.getmembers():
            parts = Path(member.name).parts
            if not parts or member.isdir():
                continue
            if not member.isfile() or len(parts) < 2 or ".." in parts:
                raise ValueError("Unsafe/nonregular sdist member")
            prefixes.add(parts[0])
            name = Path(*parts[1:]).as_posix()
            if name in result:
                raise ValueError("Duplicate sdist member")
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError("Unreadable sdist member")
            # This release narrative is not consumed by the backend or installed package.
            # Every source, data, license, build input and generated metadata byte is compared.
            if name != "CHANGELOG.md":
                result[name] = stream.read()
        if len(prefixes) != 1:
            raise ValueError("Multiple sdist roots")
        return result


def equal_payload(kind: str, actual: dict[str, bytes], expected: dict[str, bytes]) -> None:
    missing, extra = expected.keys() - actual.keys(), actual.keys() - expected.keys()
    changed = [name for name in actual.keys() & expected.keys() if actual[name] != expected[name]]
    if missing or extra or changed:
        raise ValueError(
            f"Stale {kind} payload: missing={sorted(missing)}, extra={sorted(extra)}, "
            f"changed={sorted(changed)}"
        )


def source_proof(root: Path, wheel: Path, sdist: Path, out: Path) -> dict:
    reference_wheel, reference_sdist = build_reference(root, out)
    actual_wheel, actual_sdist = wheel_payload(wheel), sdist_payload(sdist)
    equal_payload("wheel", actual_wheel, wheel_payload(reference_wheel))
    equal_payload("sdist", actual_sdist, sdist_payload(reference_sdist))
    import hashlib

    return {
        "wheelMembers": {
            name: hashlib.sha256(data).hexdigest() for name, data in sorted(actual_wheel.items())
        },
        "sdistMembers": {
            name: hashlib.sha256(data).hexdigest() for name, data in sorted(actual_sdist.items())
        },
        "referenceWheelSha256": sha(reference_wheel),
        "referenceSdistSha256": sha(reference_sdist),
        "excludedSdistNarrative": ["CHANGELOG.md"],
        "scope": "All wheel bytes and all authoritative sdist bytes match current-source build",
    }
