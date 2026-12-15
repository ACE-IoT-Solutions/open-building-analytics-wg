"""Verify a complete downloadable dry-run set independently of the build checkout."""

import argparse
import hashlib
import json
from pathlib import Path


def verify(directory: Path) -> None:
    expected = {}
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if name in expected or Path(name).name != name:
            raise ValueError("Unsafe or duplicate checksum member")
        expected[name] = digest
    actual = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in directory.iterdir()
        if p.is_file() and p.name != "SHA256SUMS"
    }
    if expected != actual:
        raise ValueError("Missing, extra or modified release artifact")
    manifest = json.loads((directory / "release.json").read_text())
    if not manifest["dryRun"] or manifest["publicationPerformed"]:
        raise ValueError("Only an explicit no-publication dry run is supported")
    matrix = json.loads((directory / "conformance.json").read_text())
    if matrix["corpusDigest"] != manifest["corpusDigest"]:
        raise ValueError("Release matrix identity mismatch")
    for language in ("python", "rust", "r", "axon", "sql", "cdl"):
        receipt = json.loads((directory / f"{language}-verification.json").read_text())
        if not receipt["nativeArtifactChecksPassed"] or not receipt["artifacts"]:
            raise ValueError(f"Unverified package: {language}")
        for name, digest in receipt["artifacts"].items():
            if actual.get(name) != digest:
                raise ValueError(f"Artifact and native receipt differ: {name}")
    print(f"Verified {len(actual)} exact release files; publication disabled")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    verify(parser.parse_args().directory)


if __name__ == "__main__":
    main()
