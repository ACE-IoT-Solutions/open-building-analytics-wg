"""Capture exact public responses under explicitly controlled capability metadata.

Run from the repository root with `uv run python docs/evidence/reset-trim-python-production/replay.py`.
This is regression evidence, not canonical card admission or new expectation authority.
"""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

from open_building_analytics.reset_trim import evaluate_request, public

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("_generated")
FIXTURES = ROOT / "packages/python/tests/reset_trim/_generated/fixtures"
PRIVATE = Path("/tmp/oba-reset-trim-python-blind-20261215")
DEST = ROOT / "packages/python/src/open_building_analytics/reset_trim"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def controlled_card(rule):
    return {
        "id": rule,
        "family": "openfdd",
        "implementations": {"python": {"status": "implemented"}},
    }


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")


def capture(name, requests, expectations):
    actual = [evaluate_request(request) for request in requests]
    (OUT / (name + "-responses.jsonl")).write_text(
        "".join(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n" for row in actual)
    )
    failures = [
        {"index": i, "expected": expected, "actual": response}
        for i, (response, expected) in enumerate(zip(actual, expectations, strict=True))
        if response != expected
    ]
    write(name + "-comparison.json", {"count": len(actual), "failures": failures})
    assert not failures


def main():
    public.describe = controlled_card
    freeze = json.loads((PRIVATE / "FREEZE.json").read_text())
    head = subprocess.check_output(
        ["git", "-C", str(PRIVATE), "rev-parse", "HEAD"], text=True
    ).strip()
    clean = subprocess.check_output(["git", "-C", str(PRIVATE), "status", "--short"], text=True)
    assert head == "ea234ff9fa429064bcc951e49abbb0df3ab39128" and not clean
    assert sha(PRIVATE / "FREEZE.json") == (
        "d513fd634605d5a9648cd0978fec419bcb22ae3b8fd8cce8e0a7e6a2840f04ff"
    )
    write(
        "private-integrity.json",
        {"commit": head, "status": clean, "freezeSha256": sha(PRIVATE / "FREEZE.json")},
    )
    parity = {}
    for module in ("admission", "evaluator", "floatops", "numeric", "transport", "__main__"):
        filename = module + ".py"
        original = PRIVATE / "reset_trim_candidate" / filename
        ported = DEST / filename
        expected = freeze["filesSha256"]["reset_trim_candidate/" + filename]
        parity[filename] = {"frozen": expected, "private": sha(original), "production": sha(ported)}
        assert expected == sha(original) == sha(ported)
    write("source-parity.json", parity)
    requests = [json.loads(line) for line in (FIXTURES / "requests.jsonl").read_text().splitlines()]
    expected = [
        json.loads(line)["expected"]
        for line in (FIXTURES / "expectations.jsonl").read_text().splitlines()
    ]
    capture("hand-70", requests, expected)
    controls = json.loads((FIXTURES / "controls.json").read_text())
    capture("api-160", [c["request"] for c in controls], [c["expected"] for c in controls])
    transport = json.loads((FIXTURES / "transport-controls.json").read_text())
    script = (
        "from open_building_analytics.reset_trim import public;"
        "public.describe=lambda rule: {'id':rule,'family':'openfdd',"
        "'implementations':{'python':{'status':'implemented'}}};"
        "from open_building_analytics.reset_trim.__main__ import main;main()"
    )
    process = subprocess.run(
        [sys.executable, "-c", script],
        input="".join(c["line"] + "\n" for c in transport),
        capture_output=True,
        text=True,
        check=True,
    )
    (OUT / "transport-14-responses.jsonl").write_text(process.stdout)
    (OUT / "transport-14-stderr.txt").write_text(process.stderr)
    actual = [json.loads(line) for line in process.stdout.splitlines()]
    assert actual == [c["expected"] for c in transport]
    write("transport-14-comparison.json", {"count": len(actual), "failures": []})
    write("fixture-hashes.json", {p.name: sha(p) for p in sorted(FIXTURES.iterdir())})
    print("Verbatim source parity; 70 hand, 160 API and 14 transport expectations pass.")


if __name__ == "__main__":
    main()
