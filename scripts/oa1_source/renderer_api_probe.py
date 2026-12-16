"""Distinct original-renderer API exception probe; no database/candidate execution."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PACKET = ROOT / "docs/evidence/oa1-hand-authority-20261216"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    original = subprocess.check_output(
        [
            "git",
            "show",
            "5e5f112f:" + (PACKET / "_generated/hand-freeze.json").relative_to(ROOT).as_posix(),
        ],
        cwd=ROOT,
    )
    assert original == (PACKET / "_generated/hand-freeze.json").read_bytes()
    for pin in json.loads(original)["files"]:
        assert hashlib.sha256((ROOT / pin["path"]).read_bytes()).hexdigest() == pin["sha256"]
    source = args.source.resolve()
    for pin in json.loads((PACKET / "_generated/source-pins.json").read_bytes())["files"]:
        assert (
            hashlib.sha256((source / pin["sourcePath"]).read_bytes()).hexdigest() == pin["sha256"]
        )
    renderer = source / "sql/fdd/render_rule.py"
    spec = importlib.util.spec_from_file_location("original_oa1_renderer_api", renderer)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    records = []
    for case in json.loads((PACKET / "_generated/index.json").read_bytes())["cases"]:
        folder = PACKET / "_generated" / case["id"]
        expected = json.loads((folder / "expected.json").read_bytes())
        if "rendererError" not in expected:
            continue
        request = json.loads((folder / "request.json").read_bytes())
        observed = None
        try:
            module.render("OA-1", poll_seconds=request["pollSeconds"], overrides=request["params"])
        except Exception as error:
            observed = dict(
                type=type(error).__name__, module=type(error).__module__, message=str(error)
            )
        assert observed is not None, case["id"]
        reason = expected["rendererError"]
        records.append(
            dict(
                id=case["id"],
                observed=observed,
                pass_=observed["type"] == reason["type"]
                and reason["messageContains"] in observed["message"],
            )
        )
    assert len(records) == 6
    (out / "receipt.json").write_text(
        json.dumps(
            dict(
                scope="DISTINCT six-control Python renderer API, no PG replay",
                sourceCommit="16b34032255f76fc4ff527c094c1b63f6f7085bd",
                handCommit="5e5f112f",
                rendererSha256=hashlib.sha256(renderer.read_bytes()).hexdigest(),
                records=records,
                PostgreSQLExecuted=False,
                candidateExecuted=False,
                originalCLIReceiptUnchanged=True,
            ),
            indent=2,
        )
        + "\n"
    )
    assert all(r["pass_"] for r in records)


if __name__ == "__main__":
    main()
