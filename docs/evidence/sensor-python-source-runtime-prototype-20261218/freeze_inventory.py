"""Read-only installed-distribution closure; never imports candidate libraries."""

import base64
import csv
from email.parser import BytesParser
import hashlib
import io
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).parent
OUT = ROOT / "_generated"
SOURCE = Path("/tmp/oba-openfdd-sensor-reference-first-20261217/dependencies")
NATIVE = Path("/tmp/oba-sensor-python-native-stale-corrected1-20261217/dependencies")
TARGETS = {"pandas": "3.1.2", "numpy": "2.5.5", "python-dateutil": "4.0.0", "tzdata": "2025.2"}


def key(name):
    return name.lower().replace("_", "-")


def pin(path):
    raw = path.read_bytes()
    return {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def inspect(base, directory, origin):
    metadata_path = directory / "METADATA"
    metadata = BytesParser().parsebytes(metadata_path.read_bytes())
    result = {
        "name": metadata["Name"],
        "version": metadata["Version"],
        "origin": origin,
        "site": str(base),
        "distInfo": directory.relative_to(base).as_posix(),
        "requiresPython": metadata["Requires-Python"],
        "requiresDist": metadata.get_all("Requires-Dist", []),
        "metadata": pin(metadata_path),
        "record": pin(directory / "RECORD"),
        "wheelMetadata": (directory / "WHEEL").read_text(),
        "directUrl": json.loads((directory / "direct_url.json").read_bytes())
        if (directory / "direct_url.json").exists()
        else None,
        "files": {},
        "omittedRows": [],
    }
    for name, encoded, length in csv.reader(io.StringIO((directory / "RECORD").read_text())):
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts:
            result["omittedRows"].append({"path": name, "basis": "Outside used site payload"})
            continue
        path = base / name
        if not path.is_file():
            assert not encoded and not length and name.endswith(".pyc"), name
            result["omittedRows"].append({"path": name, "basis": "Unhashed unused bytecode"})
            continue
        assert not path.is_symlink(), str(path)
        body = path.read_bytes()
        if encoded:
            algorithm, digest = encoded.split("=", 1)
            expected = base64.urlsafe_b64decode(digest + "=" * (-len(digest) % 4))
            assert hashlib.new(algorithm, body).digest() == expected, str(path)
        if length:
            assert len(body) == int(length), str(path)
        result["files"][name] = {
            "sha256": hashlib.sha256(body).hexdigest(),
            "bytes": len(body),
            "mode": path.stat().st_mode & 0o777,
            "recordHashVerified": bool(encoded),
        }
    return result


def main():
    OUT.mkdir(exist_ok=False)
    distributions = []
    for origin, base in [("Source", SOURCE), ("retained-native", NATIVE)]:
        for directory in sorted(base.glob("*.dist-info")):
            metadata = BytesParser().parsebytes((directory / "METADATA").read_bytes())
            selected = key(metadata["Name"]) in TARGETS
            if (origin == "Source") != selected:
                continue
            if selected:
                assert metadata["Version"] == TARGETS[key(metadata["Name"])], directory
            distributions.append(inspect(base, directory, origin))
    assert len(distributions) == 19
    files = {}
    binaries = []
    licenses = []
    for distribution in distributions:
        for name, value in distribution["files"].items():
            row = {
                **value,
                "origin": str(Path(distribution["site"]) / name),
                "distribution": distribution["name"],
            }
            assert name not in files or files[name] == row, name
            files[name] = row
            if name.endswith((".so", ".dylib", ".pyd")):
                binaries.append({"path": name, **row})
            if "license" in name.lower() or "copying" in name.lower():
                licenses.append({"path": name, **row})
    (OUT / "runtime-distributions.json").write_text(json.dumps(distributions, indent=2) + "\n")
    (OUT / "runtime-files.json").write_text(json.dumps(files, indent=2) + "\n")
    (OUT / "native-extensions.json").write_text(json.dumps(binaries, indent=2) + "\n")
    (OUT / "licenses.json").write_text(json.dumps(licenses, indent=2) + "\n")
    receipt = {
        "scope": "SOURCE_ONLY_FULL_USED_SITE_RECORD_AUTHENTICATION_NO_IMPORTS",
        "sourceTarget": TARGETS,
        "distributions": len(distributions),
        "sourceDistributions": 4,
        "retainedNativeDistributions": 15,
        "files": len(files),
        "nativeExtensionFiles": len(binaries),
        "licenseFiles": len(licenses),
        "omittedRecordRows": [
            {"distribution": d["name"], **row} for d in distributions for row in d["omittedRows"]
        ],
        "recordSelfAndUnhashedRowsPinnedByNewManifest": True,
        "originalWheelZipHashesEstablished": False,
        "siteRecordBytesAuthenticated": True,
        "candidateImportsOrCalls": 0,
        "sharedRuntimeOrDependencyChanges": False,
    }
    (OUT / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
