"""Materialize exact original Git source closure in an owned non-worktree directory."""

import hashlib
import json
import os
import posixpath
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

COMMIT = "16b34032255f76fc4ff527c094c1b63f6f7085bd"
GIT = Path("/tmp/oba-openfdd-source")
OUT = Path("/tmp/oba-cw3-pandas-original-source-final-20261217")
AUDIT = Path(__file__).parent.parent / "cw3-pandas-source-audit-20261217" / "_generated"
OUT.mkdir(exist_ok=False)
source = OUT / "source"
source.mkdir()
raw = subprocess.check_output(["git", "-C", str(GIT), "ls-tree", "-rz", COMMIT])
objects = {}
for entry in raw.split(b"\0"):
    if entry:
        metadata, name = entry.split(b"\t", 1)
        mode, kind, oid = metadata.decode().split()
        objects[name.decode()] = {"mode": mode, "kind": kind, "oid": oid}
pinned = json.loads((AUDIT / "source-pins.json").read_bytes())
selected = {
    name
    for name in objects
    if name.startswith(("open_fdd/", "roles/", "sql/fdd/"))
    or name in {"pyproject.toml", "README.md", "LICENSE", "MANIFEST.in", "setup.py", "setup.cfg"}
}
selected.update(pinned)
ledger, pending = {}, sorted(selected)
while pending:
    relative = pending.pop(0)
    info = objects[relative]
    assert info["kind"] == "blob"
    result = subprocess.run(
        ["git", "-C", str(GIT), "cat-file", "blob", info["oid"]],
        capture_output=True,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )
    if result.returncode:
        with (OUT / "exact-git-supplement.jsonl").open("a") as stream:
            stream.write(
                json.dumps(
                    {
                        "path": relative,
                        "git": info,
                        "missingStderr": result.stderr.decode(errors="replace"),
                    }
                )
                + "\n"
            )
        url = (
            "https://raw.githubusercontent.com/bbartling/open-fdd/"
            + COMMIT
            + "/"
            + urllib.parse.quote(relative)
        )
        with urllib.request.urlopen(url, timeout=60) as response:
            body = response.read()
            with (OUT / "exact-raw-fetch.jsonl").open("a") as stream:
                stream.write(
                    json.dumps(
                        {
                            "path": relative,
                            "url": url,
                            "status": response.status,
                            "etag": response.headers.get("ETag"),
                            "bytes": len(body),
                        }
                    )
                    + "\n"
                )
    else:
        body = result.stdout
    assert (
        hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest() == info["oid"]
    )
    sha = hashlib.sha256(body).hexdigest()
    if relative in pinned:
        assert sha == pinned[relative]["sha256"]
    destination = source / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    if info["mode"] == "120000":
        target = body.decode()
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(relative), target))
        assert not target.startswith("/") and not resolved.startswith("../") and resolved in objects
        if resolved not in selected:
            selected.add(resolved)
            pending.append(resolved)
        destination.symlink_to(target)
        info = {**info, "safeResolvedTarget": resolved}
    else:
        destination.write_bytes(body)
        destination.chmod(0o755 if info["mode"] == "100755" else 0o644)
    ledger[relative] = {**info, "sha256": sha, "bytes": len(body)}
assert set(pinned).issubset(ledger)
(OUT / "source-index-before.json").write_text(
    json.dumps(
        {
            "commit": COMMIT,
            "files": ledger,
            "prior108WitnessesMatched": len(pinned),
            "sourceSelection": "whole package/roles/sql-fdd + build metadata + prior source witnesses",
            "scientificCalls": 0,
        },
        indent=2,
    )
    + "\n"
)
print(
    json.dumps(
        {
            "files": len(ledger),
            "bytes": sum(value["bytes"] for value in ledger.values()),
            "priorWitnesses": len(pinned),
            "scientificCalls": 0,
        }
    )
)
