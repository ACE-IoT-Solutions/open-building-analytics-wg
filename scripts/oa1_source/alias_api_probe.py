"""Probe pre-frozen OA-1 alias controls against original renderer only."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PACKET = ROOT / "docs/evidence/oa1-alias-controls-20261216/_generated"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    frozen = subprocess.check_output(
        ["git", "show", "53ecb2cc:" + (PACKET / "hand.json").relative_to(ROOT).as_posix()],
        cwd=ROOT,
    )
    assert frozen == (PACKET / "hand.json").read_bytes()
    digest = hashlib.sha256(frozen).hexdigest()
    assert digest == json.loads((PACKET / "freeze.json").read_bytes())["handSha256"]
    source = args.source.resolve()
    pins = json.loads(
        (
            ROOT / "docs/evidence/oa1-hand-authority-20261216/_generated/source-pins.json"
        ).read_bytes()
    )["files"]
    for pin in pins:
        assert (
            hashlib.sha256((source / pin["sourcePath"]).read_bytes()).hexdigest() == pin["sha256"]
        )
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    spec = importlib.util.spec_from_file_location(
        "original_oa1_alias", source / "sql/fdd/render_rule.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    records = []
    for case in json.loads(frozen)["cases"]:
        # Decode the actual ordered JSON object; no duplicate key or reorder.
        pairs = case["orderedOverrides"]
        overrides = json.loads(json.dumps(dict(pairs)))
        assert list(overrides.items()) == [tuple(pair) for pair in pairs]
        observed: dict[str, Any] = {}
        try:
            sql = module.render("OA-1", poll_seconds=300, overrides=overrides)
            (out / (case["id"] + ".sql")).write_text(sql)
            match = re.search(r"WHEN \(([^\s]+) >= 0\.5 AND COUNT", sql)
            assert match, "Original SQL control selector missing"
            observed = {"requireRunProof": float(match[1])}
        except Exception as error:
            observed = {"type": type(error).__name__, "message": str(error)}
        wanted = case["expected"]
        passed = (
            observed == wanted
            if "requireRunProof" in wanted
            else observed.get("type") == wanted["type"]
            and wanted["messageContains"] in observed.get("message", "")
        )
        records.append({"id": case["id"], "observed": observed, "pass": passed})
    receipt = {
        "scope": "FIRST distinct alias API23, no PostgreSQL/candidate",
        "handCommit": "53ecb2cc",
        "handSha256": digest,
        "sourceFilesVerified": len(pins),
        "records": records,
    }
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    assert all(record["pass"] for record in records)


if __name__ == "__main__":
    main()
