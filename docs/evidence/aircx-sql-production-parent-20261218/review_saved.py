"""Independently review current SQL reports and original full bodies; no evaluator calls."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import jsonschema

ROOT = Path(__file__).resolve().parents[3]
EPOCH = Path(sys.argv[1])
OUT = Path(__file__).with_name("_generated")
HELPER = ROOT / "docs/evidence/aircx-sql-parent-semantic-review-20261218/review_saved.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    sys.path.insert(0, str(ROOT))
    from conformance.provenance import corpus_digest

    current_digest = corpus_digest(ROOT, "sql")
    spec = importlib.util.spec_from_file_location("saved_private_review", HELPER)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    cases = sorted(ROOT.glob("rules/aircx/*/vectors/*/case.json"))
    assert len(cases) == 454
    expected = {}
    git = subprocess.Popen(
        ["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    )
    for path in cases:
        pair = []
        for member in (path, path.with_name("expected.json")):
            relative = member.relative_to(ROOT).as_posix()
            git.stdin.write((helper.AUTHORITY + ":" + relative + "\n").encode())
            git.stdin.flush()
            header = git.stdout.readline().split()
            assert len(header) == 3 and header[1] == b"blob"
            raw = git.stdout.read(int(header[2]))
            assert git.stdout.read(1) == b"\n" and raw == member.read_bytes()
            pair.append(json.loads(raw))
        case, hand = pair
        key = (case["conditionId"], case["id"])
        assert key not in expected
        expected[key] = helper.expand_expected(hand, helper.expand_case(case))
    git.stdin.close()
    assert git.wait() == 0
    cards = [(p, json.loads(p.read_bytes())) for p in sorted((ROOT / "rules").rglob("card.yaml"))]
    counts = {"nodes": 0, "numericBits": 0, "negativeZeros": 0}
    summaries = {}
    schema = json.loads((ROOT / "conformance/results.schema.json").read_bytes())
    output_validator = jsonschema.Draft202012Validator(
        json.loads((ROOT / "spec/aircx-completed-output.schema.json").read_bytes())
    )
    for engine, rules, total in (("postgres", 85, 2455), ("duckdb", 64, 1883)):
        required = set()
        for path, card in cards:
            if card["implementations"]["sql"]["status"] == "not_implemented":
                continue
            if engine == "duckdb" and {"profile", "sourceScreening"}.intersection(card["pipeline"]):
                continue
            required.update(
                (card["id"], json.loads(p.read_bytes())["id"])
                for p in path.parent.glob("vectors/*/case.json")
            )
        assert len(required) == total and len({r for r, _ in required}) == rules
        report_path = EPOCH / "root-source/conformance/results" / f"sql-{engine}.json"
        report = json.loads(report_path.read_bytes())
        jsonschema.validate(report, schema)
        assert report["language"] == "sql" and report["engine"] == engine
        assert report["corpusDigest"] == current_digest
        rows = report["results"]
        keys = [(row["ruleId"], row["caseId"]) for row in rows]
        assert len(keys) == len(set(keys)) == total and set(keys) == required
        assert all(
            row["pass"] is True and row["level"] == 2 and row["differences"] == [] for row in rows
        )
        raw_path = Path(str(report_path) + ".aircx-first.jsonl")
        records = [json.loads(line) for line in raw_path.read_bytes().splitlines()]
        assert records[0]["installedArtifact"]["artifact"]["phase"] == "production"
        assert len(records) == 455
        seen = set()
        for record in records[1:]:
            key = (record["ruleId"], record["caseId"])
            assert key in expected and key not in seen
            seen.add(key)
            assert record["exit"] == 0
            args = record["argv"]
            assert args[args.index("--condition") + 1] == key[0]
            assert args[args.index("--backend") + 1] == engine
            wire = bytes.fromhex(record["stdoutHex"])
            assert len(wire.splitlines()) == 1
            actual = json.loads(wire)
            output_validator.validate(actual)
            helper.compare(actual, expected[key], engine + "/" + key[1], counts)
        assert seen == expected.keys()
        summaries[engine] = {
            "rules": rules,
            "cases": total,
            "originalWholeBodies": len(seen),
            "reportSha256": sha(report_path.read_bytes()),
            "rawSha256": sha(raw_path.read_bytes()),
            "corpusDigest": report["corpusDigest"],
        }
    receipt = {
        "savedOnly": True,
        "authority": helper.AUTHORITY,
        "engines": summaries,
        "counts": counts,
    }
    (OUT / "saved-review.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("Independent current SQL report membership and 908 original full bodies PASS", counts)


if __name__ == "__main__":
    main()
