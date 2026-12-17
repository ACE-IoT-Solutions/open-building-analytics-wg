"""Closed APAR Axon reference assets for provenance and ordinary source copies only."""

import hashlib
import json
from pathlib import Path

DATASET = "docs/evidence/apar-axon-private-source-20261216/_generated/cases351.json"
PINS = {
    DATASET: "94636ac84b80f1b2fcd029c56369f9ad6a3042870659e387b3e99ed970be710c",
    "packages/axon/native/apar/authority.json": "d6a5cf7bb269ee232620b02c4941bb14696b55aa4747d7c6b6c7ccd5c859eee2",
    "docs/evidence/apar-r-native-20261216/_generated/python-frozen351.json": "23dd5087fc7b44c97ca86308284e8470a0fd950897a84d7dd2b1d722fcafbf4a",
    "docs/evidence/apar-r-native-20261216/_generated/rust-frozen351.json": "6a1d14e5f2560134b1b79987719b21bf52fc56055b1805bfa7618d7e7352a28b",
}


def authority_paths(root):
    root = Path(root)
    paths = [root / "conformance/apar_axon_authority.py"]
    for name, expected in PINS.items():
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Original APAR Axon reference custody differs: " + name)
        paths.append(path)
    rows = json.loads((root / DATASET).read_bytes())
    if len(rows) != 351 or len({(r["ruleId"], r["caseId"]) for r in rows}) != 351:
        raise ValueError("Original APAR351 membership differs")
    for row in rows:
        for item in row["files"]:
            relative = Path(item["path"])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("Unsafe original APAR authority path")
            path = root / relative
            if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError("Original APAR hand/input bytes differ: " + item["path"])
            paths.append(path)
    return sorted(set(paths))


def copy_context(source, destination):
    import shutil

    for path in authority_paths(source):
        target = destination / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
