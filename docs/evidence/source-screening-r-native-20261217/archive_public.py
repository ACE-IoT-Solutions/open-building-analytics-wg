"""Archive already-saved public qualification evidence; never run an evaluator."""

from __future__ import annotations

import hashlib
import json
import sys
import tarfile
from pathlib import Path


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    source, destination, receipt_path = map(Path, sys.argv[1:])
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if destination.exists() or source in destination.parents:
        raise ValueError("Archive must be new and outside its source")
    paths = sorted(source.rglob("*"))
    if any(path.is_symlink() for path in paths):
        raise ValueError("Evidence must contain regular files, not symlinks")
    paths = [path for path in paths if path.is_file()]
    records = {
        str(path.relative_to(source)): {"bytes": path.stat().st_size, "sha256": sha(path)}
        for path in paths
    }
    manifest = source / "MANIFEST.json"
    if manifest.exists():
        raise ValueError("Do not overwrite a previous ledger")
    manifest.write_text(json.dumps(records, indent=2) + "\n")
    paths.append(manifest)
    with tarfile.open(destination, "w:gz") as archive:
        for path in paths:
            info = archive.gettarinfo(str(path), str(path.relative_to(source)))
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with path.open("rb") as stream:
                archive.addfile(info, stream)
    seen = set()
    with tarfile.open(destination, "r:gz") as archive:
        for member in archive:
            name = member.name
            if not member.isfile() or name in seen or Path(name).is_absolute():
                raise ValueError(f"Invalid member: {name}")
            if ".." in Path(name).parts:
                raise ValueError(f"Unsafe member: {name}")
            seen.add(name)
            stream = archive.extractfile(member)
            assert stream is not None
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
            expected = records.get(name)
            if name == "MANIFEST.json":
                assert actual == sha(manifest)
            else:
                assert expected is not None
                assert member.size == expected["bytes"] and actual == expected["sha256"]
    assert seen == set(records) | {"MANIFEST.json"}
    receipt = {
        "archive": str(destination),
        "sha256": sha(destination),
        "bytes": destination.stat().st_size,
        "payloadFiles": len(records),
        "expandedPayloadBytes": sum(record["bytes"] for record in records.values()),
        "manifestSha256": sha(manifest),
        "allMembersVerified": True,
        "evaluatorsRun": False,
    }
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
