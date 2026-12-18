"""Verify saved normal reports and raw capture framing without evaluating a rule."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import jsonschema


def sha(body):
    return hashlib.sha256(body).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("epoch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root, epoch = args.root, args.epoch
    sys.path.insert(0, str(root))
    from conformance.provenance import corpus_digest

    before = json.loads((epoch / "before.json").read_bytes())
    members = json.loads((epoch / "source-membership-before.json").read_bytes())
    schema = json.loads((root / "conformance/results.schema.json").read_bytes())
    summaries = {}
    reports = {}
    for language in ("python", "rust"):
        body = (epoch / f"{language}.json").read_bytes()
        report = json.loads(body)
        reports[language] = report
        jsonschema.validate(report, schema)
        rows = report["results"]
        keys = [(row["ruleId"], row["caseId"]) for row in rows]
        assert len(keys) == len(set(keys)) == 3405
        assert set(keys) == set(map(tuple, members[language]))
        assert len({row["ruleId"] for row in rows}) == 97
        assert all(
            row["pass"] is True and row["level"] == 2 and row["differences"] == [] for row in rows
        )
        assert report["language"] == language
        assert report["corpusDigest"] == corpus_digest(root, language)
        assert report["corpusDigest"] == before[language + "CorpusDigest"]
        summaries[language] = {
            "rules": 97,
            "cases": 3405,
            "reportSha256": sha(body),
            "corpusDigest": report["corpusDigest"],
        }
    ledger = [
        json.loads(line)
        for line in (epoch / "python-actual-ledger.jsonl").read_bytes().splitlines()
    ]
    assert [(r["ruleId"], r["caseId"]) for r in ledger] == [
        (r["ruleId"], r["caseId"]) for r in reports["python"]["results"]
    ]
    with (epoch / "python-actual-before-comparison.pickle-stream").open("rb") as stream:
        for position, row in enumerate(ledger):
            assert row["ordinal"] == position and row["offset"] == stream.tell()
            size = struct.unpack(">Q", stream.read(8))[0]
            body = stream.read(size)
            assert size == row["bytes"] == len(body) and sha(body) == row["sha256"]
        assert stream.read() == b""
    site = root / ".venv/lib/python3.13/site-packages"
    after = {}
    for path in sorted(site.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            body = path.read_bytes()
            after[path.relative_to(site).as_posix()] = {"bytes": len(body), "sha256": sha(body)}
    assert after == before["dependencies"]
    receipt = {
        "normalReports": summaries,
        "pythonActualBeforeComparisonFrames": len(ledger),
        "opaqueFramesRereadWithoutDeserialization": True,
        "dependencyMembers": len(after),
        "dependencyDrift": 0,
        "rustNormalScope": "Actual unchanged normal producer report; not a new raw-body SDK campaign",
    }
    args.output.write_text(json.dumps(receipt, indent=2) + "\n")
    print("Saved current normal reports: Python97/3405, Rust97/3405; captures/dependencies PASS")


if __name__ == "__main__":
    main()
