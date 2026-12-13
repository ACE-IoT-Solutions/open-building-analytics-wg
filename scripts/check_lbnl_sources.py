"""Reproduce the public LBNL source audit pin without executing downloaded code."""

import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, help="Read a pre-downloaded source tree instead")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "spec/upstream/lbnl-buildings.lock.json").read_text())

    def check(entry):
        if args.directory:
            content = (args.directory / entry["path"]).read_bytes()
        else:
            with urllib.request.urlopen(entry["url"], timeout=30) as response:
                content = response.read()
        if hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise ValueError(f"{entry['path']}: source hash differs from reviewed pin")
        return entry["path"]

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        verified = list(pool.map(check, manifest["files"]))
    print(f"LBNL Buildings {manifest['release']}: {len(verified)} public source hashes verified")
    print(
        "Scope: control structure and operator semantics; exact FC predicates use other witnesses."
    )


if __name__ == "__main__":
    main()
