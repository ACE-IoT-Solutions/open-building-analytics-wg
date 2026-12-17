"""Archive exact saved original observations/runtime; do not execute source code."""

import csv
import hashlib
import io
import json
import stat
import tarfile
from pathlib import Path, PurePosixPath

DOC = Path(__file__).parent
FIRST = Path("/tmp/oba-cw3-pandas-original-first-20261217")
FINAL = Path("/tmp/oba-cw3-pandas-original-source-final-20261217")
SECOND = Path("/tmp/oba-cw3-pandas-original-source-closed-20261217")
ENV = Path("/tmp/oba-cw3-pandas-original-env-20261217")
SITE = ENV / "lib/python3.13/site-packages"
OUT = Path("/tmp/oba-cw3-pandas-original-portable-20261217")
OUT.mkdir(exist_ok=False)
entries = {}


def add(name, path, body=None):
    assert name not in entries and not PurePosixPath(name).is_absolute()
    assert ".." not in PurePosixPath(name).parts
    if body is None:
        body = path.readlink().as_posix().encode() if path.is_symlink() else path.read_bytes()
    entries[name] = {
        "path": path,
        "body": body,
        "mode": stat.S_IMODE(path.stat().st_mode) if not path.is_symlink() else 0o644,
    }


for prefix, root in (("first", FIRST), ("failed-cache-closure", SECOND)):
    for path in sorted(root.rglob("*")):
        if path.is_file() or path.is_symlink():
            add(prefix + "/" + str(path.relative_to(root)), path)
source_index = json.loads((FINAL / "source-index-before.json").read_bytes())["files"]
for relative, pin in source_index.items():
    path = FINAL / "source" / relative
    add("source-original/" + relative, path)
    assert (
        hashlib.sha256(entries["source-original/" + relative]["body"]).hexdigest() == pin["sha256"]
    )
for path in sorted(FINAL.iterdir()):
    if path.is_file():
        add("source-custody/" + path.name, path)
for path in sorted((FINAL / "artifacts").glob("*")):
    add("original-artifacts/" + path.name, path)
for path in sorted(DOC.rglob("*")):
    if path.is_file():
        add("probe-freeze/" + str(path.relative_to(DOC)), path)
for path in sorted(Path("/tmp").glob("oba-cw3-pandas-original-*-20261217.log")):
    add("setup-logs/" + path.name, path)
# Preserve actual installed distribution files, including dependency native libraries.
for record in sorted(SITE.glob("*.dist-info/RECORD")):
    paths = {record}
    for relative, _, _ in csv.reader(record.open()):
        path = (SITE / relative).absolute()
        if path.is_file():
            paths.add(path)
    for path in sorted(paths):
        resolved = path.resolve()
        assert resolved.is_relative_to(ENV.resolve()), resolved
        name = "runtime/env/" + str(resolved.relative_to(ENV.resolve()))
        if name not in entries:
            add(name, path)
interpreter = (ENV / "bin/python").resolve()
add("runtime/used-python-interpreter", interpreter)
manifest = {
    "format": "cw3-first-original-pandas-portable-v1",
    "scope": "first source-oracle observations only, not native/card admission",
    "sourceSymlinkRepresentation": "original Git link blobs stored as regular payload; original modes/targets in source index",
    "runtimeLimit": "actual installed packages and used Python executable, not a complete macOS/system-library image",
    "members": {
        name: {
            "sha256": hashlib.sha256(value["body"]).hexdigest(),
            "bytes": len(value["body"]),
            "mode": value["mode"],
        }
        for name, value in sorted(entries.items())
    },
}
manifest_body = (json.dumps(manifest, indent=2) + "\n").encode()
(OUT / "MANIFEST.json").write_bytes(manifest_body)
archive = OUT / "cw3-first-original-pandas-proof.tar.gz"
with tarfile.open(archive, "w:gz", compresslevel=6) as tar:
    for name, value in sorted(entries.items()):
        item = tarfile.TarInfo(name)
        item.size, item.mode, item.mtime = len(value["body"]), value["mode"], 0
        tar.addfile(item, io.BytesIO(value["body"]))
    item = tarfile.TarInfo("MANIFEST.json")
    item.size, item.mode, item.mtime = len(manifest_body), 0o644, 0
    tar.addfile(item, io.BytesIO(manifest_body))
seen = set()
with tarfile.open(archive, "r:gz") as tar:
    for member in tar:
        assert member.isfile() and member.name not in seen
        seen.add(member.name)
        body = tar.extractfile(member).read()
        expected = manifest_body if member.name == "MANIFEST.json" else entries[member.name]["body"]
        assert body == expected
assert seen == set(entries) | {"MANIFEST.json"}
receipt = {
    "archive": str(archive),
    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
    "bytes": archive.stat().st_size,
    "payloadMembers": len(entries),
    "payloadBytes": sum(len(value["body"]) for value in entries.values()),
    "manifestSha256": hashlib.sha256(manifest_body).hexdigest(),
    "allMembersReadBack": True,
    "scientificReplay": False,
}
(OUT / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt))
