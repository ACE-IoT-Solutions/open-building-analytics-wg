"""Bind compiled pod bytes/resources/source to the current source-owned Xeto build."""

import json
from pathlib import Path
import zipfile

from packages.axon.fantom.metadata import digest, metadata
from packages.axon.fantom.runtime import PACKAGE, BUILD, ROOT
from packages.axon.harness.library_guard import source_files, verify_library

ARTIFACT = BUILD / "work/lib/fan/aceiotOba.pod"
WITNESS = BUILD / "pod-witness.json"


def archive_contents(artifact: Path):
    with zipfile.ZipFile(artifact) as archive:
        for path in sorted(
            [*(PACKAGE / "fantom/fan").glob("*.fan"), *(PACKAGE / "fantom/test").glob("*.fan")]
        ):
            if archive.read("src/" + path.name) != path.read_bytes():
                raise ValueError("Pod source differs: " + path.name)
            if "fcode/" + path.stem + ".fcode" not in archive.namelist():
                raise ValueError("Missing compiled pod class: " + path.stem)
        if (
            archive.read("res/aceiot.oba.xetolib")
            != (PACKAGE / "lib/xeto/aceiot.oba.xetolib").read_bytes()
        ):
            raise ValueError("Bundled Xeto archive differs")
        for name in ("LICENSE", "NOTICE"):
            if archive.read("res/" + name) != (PACKAGE / name).read_bytes():
                raise ValueError("Bundled notice differs")
        if json.loads(archive.read("res/bindings.json")) != metadata(PACKAGE):
            raise ValueError("Bundled canonical binding metadata differs")


def verify_pod():
    image = verify_library(PACKAGE, ROOT)
    record = json.loads(WITNESS.read_text())
    if record["sources"] != source_files(PACKAGE):
        raise ValueError("Stale compiled Fantom source")
    if record["image"] != image or record["podSha256"] != digest(ARTIFACT):
        raise ValueError("Fantom pod or runtime identity changed")
    archive_contents(ARTIFACT)
    return record
