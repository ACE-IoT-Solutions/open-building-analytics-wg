"""Independent saved stream/manifest/reference validation. Never extracts files."""

from pathlib import Path, PurePosixPath
import hashlib
import json
import tarfile

ROOT = Path(__file__).resolve().parent


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe(name):
    p = PurePosixPath(name)
    assert name and not p.is_absolute() and ".." not in p.parts and str(p) == name, name


def main():
    raw = (ROOT / "MANIFEST.json").read_bytes()
    manifest = json.loads(raw)
    receipt = json.loads((ROOT / "receipt.json").read_bytes())
    assert hashlib.sha256(raw).hexdigest() == receipt["manifestSha256"]
    assert sha(ROOT / "proof.tar.gz") == receipt["archiveSha256"]
    seen = set()
    expanded = 0
    with tarfile.open(ROOT / "proof.tar.gz", mode="r|gz") as archive:
        for item in archive:
            safe(item.name)
            assert item.name not in seen and item.isfile()
            seen.add(item.name)
            data = archive.extractfile(item).read()
            expanded += len(data)
            if item.name == "MANIFEST.json":
                assert data == raw and item.mode == 0o644
            else:
                pin = manifest["physicalFiles"][item.name]
                assert len(data) == pin["bytes"] == item.size and item.mode == pin["mode"]
                assert hashlib.sha256(data).hexdigest() == pin["sha256"]
    assert seen == set(manifest["physicalFiles"]) | {"MANIFEST.json"}
    bases = {}
    for name, pin in manifest["externalArchives"].items():
        base_raw = Path(pin["manifestPath"]).read_bytes()
        assert hashlib.sha256(base_raw).hexdigest() == pin["manifestSha256"]
        assert sha(Path(pin["path"])) == pin["archiveSha256"]
        bases[name] = json.loads(base_raw)

    def resolve(base_name, member, trail=()):
        assert (base_name, member) not in trail
        base = bases[base_name]
        if "logicalFiles" not in base:
            return base["files"][member]
        row = base["logicalFiles"][member]
        storage = row["storage"]
        if "object" in storage:
            physical = base["physicalFiles"][storage["object"]]
            assert all(row[k] == physical[k] for k in ("sha256", "bytes"))
        else:
            prior = resolve(storage["external"], storage["member"], trail + ((base_name, member),))
            assert all(row[k] == prior[k] for k in ("sha256", "bytes", "mode"))
        return row

    external_count = 0
    for name, row in manifest["logicalFiles"].items():
        safe(name)
        storage = row["storage"]
        if "object" in storage:
            physical = manifest["physicalFiles"][storage["object"]]
            assert all(row[k] == physical[k] for k in ("sha256", "bytes"))
        else:
            external_count += 1
            prior = resolve(storage["external"], storage["member"])
            assert all(row[k] == prior[k] for k in ("sha256", "bytes", "mode"))
    result = {
        "result": "PASS_FULL_PHYSICAL_STREAM_AND_CLOSED_LOGICAL_REFERENCES",
        "physicalRegularMembers": len(seen),
        "expandedBytesIncludingManifest": expanded,
        "logicalFiles": len(manifest["logicalFiles"]),
        "externalReferences": external_count,
        "archiveSha256": receipt["archiveSha256"],
        "manifestSha256": receipt["manifestSha256"],
        "extraction": False,
        "nativeOrSourceCalls": 0,
        "scope": manifest["scope"],
    }
    assert expanded == receipt["expandedBytesIncludingManifest"]
    (ROOT / "stream-review.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
