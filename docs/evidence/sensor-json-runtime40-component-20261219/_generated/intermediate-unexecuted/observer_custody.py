"""Read-only metadata custody. No Source/candidate imports or target calls."""

from pathlib import Path
import hashlib
import json
import os
import stat

ROOT = Path("/tmp/oba-oa1-contract-draft-20261216")
ORIGINAL = Path("/tmp/oba-openfdd-sensor-reference-first-20261217")
SOURCE = ORIGINAL / "source-closure-corrected1"
DEPS = ORIGINAL / "dependencies"
ACTORS = ORIGINAL / "actors"
PYTHON_ROOT = Path("/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none")
FINDINGS = Path("/tmp/oba-sensor-json-runtime-source-precall-20261218")
PROTECTED = [
    "docs/evidence/cw3-primary-native-private-20261217/_generated/rust-asof-first",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/rust-typed-raw-first",
    "docs/plans/cw3-public-profile-proposal-20261217/metadata-proposal",
]


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file(path):
    return {
        "path": str(path),
        "sha256": sha(path),
        "bytes": path.stat().st_size,
        "mode": stat.S_IMODE(path.stat().st_mode),
    }


def inventory(root):
    files = []
    links = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            links[path.relative_to(root).as_posix()] = {
                "target": os.readlink(path),
                "resolved": str(path.resolve()),
                "file": file(path) if path.is_file() else None,
            }
        elif path.is_file():
            files.append(file(path))
    return {"root": str(root), "files": files, "links": links}


def authenticate(root, manifest):
    frozen = json.loads(manifest.read_bytes())["members"]
    actual = {
        p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() or p.is_symlink()
    }
    assert actual == set(frozen), (str(root), "original manifest membership differs")
    for name, pin in frozen.items():
        path = root / name
        if pin["mode"] == "120000":
            assert path.is_symlink() and path.readlink().as_posix() == pin["target"]
            raw = os.readlink(path).encode()
        else:
            assert not path.is_symlink()
            raw = path.read_bytes()
        assert len(raw) == pin["bytes"] and hashlib.sha256(raw).hexdigest() == pin["sha256"], str(
            path
        )
    return {"manifest": file(manifest), "inventory": inventory(root)}


def original_source():
    return authenticate(SOURCE, ORIGINAL / "source-closure-corrected1-MANIFEST.json")


def dependencies():
    return authenticate(DEPS, ORIGINAL / "dependency-MANIFEST.json")


def actors():
    return inventory(ACTORS)


def runtime():
    system = Path("/System/Library/CoreServices/SystemVersion.plist")
    return {
        "interpreterTree": inventory(PYTHON_ROOT),
        "systemMetadata": [file(system)],
        "platform": list(os.uname()),
        "limits": "Python tree+system version, not whole OS/dyld snapshot",
    }


def source52():
    frozen_path = Path(
        "/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218/source-inputs.json"
    )
    frozen = json.loads(frozen_path.read_bytes())
    for row in frozen["files"]:
        path = ROOT / row["path"]
        current = file(path)
        assert all(current[k] == row[k] for k in ("sha256", "bytes", "mode")), str(path)
    return {
        "frozenManifest": file(frozen_path),
        "source": frozen,
        "protected": {name: inventory(ROOT / name) for name in PROTECTED},
        "oldArchives": [
            file(Path("/tmp/oba-sensor-fingerprint24-portable-20261218/proof.tar.gz")),
            file(Path("/tmp/oba-sensor98-portable-20261218/proof.tar.gz")),
        ],
    }


def findings():
    assert (
        sha(FINDINGS / "MANIFEST.json")
        == "aca256d9ee79eb689bb3f0e1e2a4cf121a4476c2060ff769e97663b7aa4d6b7b"
    )
    manifest = json.loads((FINDINGS / "MANIFEST.json").read_bytes())
    actual = {p.relative_to(FINDINGS).as_posix() for p in FINDINGS.rglob("*") if p.is_file()}
    assert actual == {r["path"] for r in manifest["files"]} | {"MANIFEST.json"}
    for row in manifest["files"]:
        current = file(FINDINGS / row["path"])
        assert all(current[k] == row[k] for k in ("sha256", "bytes", "mode"))
    return inventory(FINDINGS)


FUNCTIONS = {
    "originalSourceUnchanged": original_source,
    "dependenciesUnchanged": dependencies,
    "originalActorsUnchanged": actors,
    "interpreterRuntimeUnchanged": runtime,
    "source52AndProtectedUnchanged": source52,
    "findingsControlsUnchanged": findings,
}


def observe_all():
    return {name: fn() for name, fn in FUNCTIONS.items()}
