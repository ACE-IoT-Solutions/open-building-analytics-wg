"""Once-only byte stream of the already closed saved-proof manifest."""

from pathlib import Path
import gzip
import hashlib
import io
import json
import tarfile

ROOT = Path(__file__).resolve().parent


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    raw = (ROOT / "MANIFEST.json").read_bytes()
    manifest = json.loads(raw)
    closure = json.loads((ROOT / "base-closure.json").read_bytes())
    assert hashlib.sha256(raw).hexdigest() == closure["manifestSha256"]
    assert not (ROOT / "proof.tar.gz").exists()
    for base in manifest["externalArchives"].values():
        assert sha(Path(base["path"])) == base["archiveSha256"]
        assert sha(Path(base["manifestPath"])) == base["manifestSha256"]
    with (ROOT / "proof.tar.gz").open("xb") as target:
        with gzip.GzipFile(filename="", fileobj=target, mode="wb", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w|") as archive:
                for name, pin in sorted(manifest["physicalFiles"].items()):
                    data = Path(pin["sourcePath"]).read_bytes()
                    assert (
                        len(data) == pin["bytes"]
                        and hashlib.sha256(data).hexdigest() == pin["sha256"]
                    )
                    item = tarfile.TarInfo(name)
                    item.size = len(data)
                    item.mode = pin["mode"]
                    archive.addfile(item, io.BytesIO(data))
                item = tarfile.TarInfo("MANIFEST.json")
                item.size = len(raw)
                item.mode = 0o644
                archive.addfile(item, io.BytesIO(raw))
    receipt = {
        "archiveSha256": sha(ROOT / "proof.tar.gz"),
        "archiveBytes": (ROOT / "proof.tar.gz").stat().st_size,
        "manifestSha256": hashlib.sha256(raw).hexdigest(),
        "physicalObjects": len(manifest["physicalFiles"]),
        "physicalPayloadBytes": sum(r["bytes"] for r in manifest["physicalFiles"].values()),
        "regularMembersIncludingManifest": len(manifest["physicalFiles"]) + 1,
        "expandedBytesIncludingManifest": sum(
            r["bytes"] for r in manifest["physicalFiles"].values()
        )
        + len(raw),
        "logicalFiles": len(manifest["logicalFiles"]),
        "externalReferences": sum(
            "external" in r["storage"] for r in manifest["logicalFiles"].values()
        ),
        "scope": manifest["scope"],
        "nativeInvocations": 1,
        "scientificReplay": False,
    }
    (ROOT / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
