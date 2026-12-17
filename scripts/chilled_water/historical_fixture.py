"""Restore frozen v3 metadata verbatim for refusal controls, never rerender history."""

import hashlib
import json
from pathlib import Path
import tarfile

ARCHIVE = "docs/evidence/chw1-public-facade-development-20261216/_generated/first-source-development-proof.tar.gz"
PIN = "c92bbab5ec89cc6ce05458868aca68cd300ee2e16a02f052d603c5d11ec826ba"
PREFIX = "physical-fixtures/positive-metadata-v3/"
HISTORY = "docs/evidence/chw1-registered-sdk-recut-20261217/_generated/prototype-v3/python"


def restore(output, root):
    output = Path(output)
    if output.exists():
        raise ValueError("Preserve prior historical fixture")
    archive = root / ARCHIVE
    if hashlib.sha256(archive.read_bytes()).hexdigest() != PIN:
        raise ValueError("Frozen v3 proof archive differs")
    seen = set()
    with tarfile.open(archive) as members:
        for member in members:
            if not member.name.startswith(PREFIX) or member.isdir():
                continue
            relative = Path(member.name.removeprefix(PREFIX))
            if (
                not member.isfile()
                or relative.is_absolute()
                or ".." in relative.parts
                or relative in seen
            ):
                raise ValueError("Unsafe historical fixture member")
            seen.add(relative)
            stream = members.extractfile(member)
            if stream is None:
                raise ValueError("Missing regular historical member body")
            body = stream.read()
            path = output / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
    index = json.loads((root / HISTORY / "authority-index.json").read_bytes())
    contract = json.loads((root / HISTORY / "contract.json").read_bytes())
    expected = {item["path"]: item["sha256"] for item in index["files"]}
    expected.update(
        {
            contract["cardPath"]: contract["qualifiedCardSha256"],
            contract["manifestPath"]: contract["qualifiedManifestSha256"],
            "spec/evaluation-profiles/registry.json": "790eafdccfc7119cdd17d77c114c399d53552ba83bdf653367bcfa65d3729f99",
        }
    )
    if {path.as_posix() for path in seen} != set(expected):
        raise ValueError("Historical v3 fixture membership differs")
    for name, digest in expected.items():
        if hashlib.sha256((output / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Historical v3 byte changed: " + name)
