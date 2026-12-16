"""Observe original pinned Python renderer literal formatting after hand freeze."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PACKET = ROOT / "docs/evidence/oa1-canonical-contract-draft-20261216/literal-controls/_generated"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    hand = (PACKET / "hand.json").read_bytes()
    assert hand == subprocess.check_output(
        ["git", "show", "f363754a:" + (PACKET / "hand.json").relative_to(ROOT).as_posix()], cwd=ROOT
    )
    digest = hashlib.sha256(hand).hexdigest()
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
    path = source / "sql/fdd/render_rule.py"
    spec = importlib.util.spec_from_file_location("original_oa1_literal", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    records = []
    for case in json.loads(hand)["cases"]:
        actual = module._format_value(case["value"])
        records.append({"id": case["id"], "literal": actual, "pass": actual == case["literal"]})
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    (out / "receipt.json").write_text(
        json.dumps(
            {
                "scope": "FIRST14 original formatter only; no detector, PG or Rust candidate",
                "handCommit": "f363754a",
                "handSha256": digest,
                "formatterSourceSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "records": records,
            },
            indent=2,
        )
        + "\n"
    )
    assert len(records) == 14 and all(r["pass"] for r in records)


if __name__ == "__main__":
    main()
