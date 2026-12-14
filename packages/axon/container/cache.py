"""Save/restore only the owned pinned runtime image; never inspect or prune other images."""

import hashlib
import json
from pathlib import Path
import subprocess


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def inspect(image: str):
    result = subprocess.run(
        ["podman", "image", "inspect", image],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)[0]


def restore(image: str, archive: Path, inputs_digest: str) -> bool:
    metadata = archive.with_suffix(".json")
    if not archive.exists() or not metadata.exists():
        return False
    record = json.loads(metadata.read_text())
    if record["inputsDigest"] != inputs_digest:
        return False
    if digest(archive) != record["archiveSha256"]:
        raise ValueError("Owned image archive checksum mismatch")
    subprocess.run(["podman", "load", "-i", str(archive)], check=True)
    if inspect(image)["Id"] != record["imageId"]:
        raise ValueError("Restored image identity mismatch")
    return True


def save(image: str, archive: Path, inputs_digest: str):
    archive.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["podman", "save", "--format=oci-archive", "-o", str(archive), image],
        check=True,
    )
    state = inspect(image)
    record = {
        "inputsDigest": inputs_digest,
        "archiveSha256": digest(archive),
        "imageId": state["Id"],
        "imageDigest": state["Digest"],
        "architecture": state["Architecture"],
        "image": image,
    }
    archive.with_suffix(".json").write_text(json.dumps(record, indent=2) + "\n")
