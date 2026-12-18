"""Parent saved-only R report and scoped original-body review; no R/evaluator calls."""

import hashlib
import json
from pathlib import Path
import struct
import sys

import jsonschema

ROOT = Path(__file__).resolve().parents[3]
EPOCH = Path(sys.argv[1])
OUT = Path(__file__).with_name("_generated")
NUMBERS = 0


def loads(raw):
    return json.loads(raw, parse_int=lambda token: -0.0 if token == "-0" else int(token))


def exact(actual, expected, path=""):
    global NUMBERS
    if type(expected) in (int, float):
        assert type(actual) in (int, float), path
        assert struct.pack(">d", float(actual)) == struct.pack(">d", float(expected)), path
        NUMBERS += 1
    elif isinstance(expected, dict):
        assert type(actual) is dict and actual.keys() == expected.keys(), path
        for key in expected:
            exact(actual[key], expected[key], path + "/" + key)
    elif isinstance(expected, list):
        assert type(actual) is list and len(actual) == len(expected), path
        if path == "/source_summary":
            left = {row["equipment_id"]: row for row in actual}
            right = {row["equipment_id"]: row for row in expected}
            assert len(left) == len(actual) and len(right) == len(expected)
            exact(left, right, path + "/by-equipment")
        else:
            for position, (left, right) in enumerate(zip(actual, expected, strict=True)):
                exact(left, right, path + "/" + str(position))
    else:
        assert type(actual) is type(expected) and actual == expected, path


def main():
    sys.path.insert(0, str(ROOT))
    from conformance.provenance import corpus_digest

    pins = loads((EPOCH / "SOURCE-PLAN-PINS.json").read_bytes())
    report_body = (EPOCH / "work/r97-current-report.json").read_bytes()
    report = loads(report_body)
    jsonschema.validate(report, loads((ROOT / "conformance/results.schema.json").read_bytes()))
    assert report["language"] == "r" and report["corpusDigest"] == corpus_digest(ROOT, "r")
    expected = {(row["ruleId"], row["caseId"]): row for row in pins["ordinaryCases"]}
    assert len(expected) == len(report["results"]) == 3405
    keys = [(row["ruleId"], row["caseId"]) for row in report["results"]]
    assert len(set(keys)) == 3405 and set(keys) == expected.keys()
    assert len({key[0] for key in keys}) == 97
    assert all(
        row["level"] == 2
        and row["pass"] is True
        and row["differences"] == []
        and "4.6.2" in row["runtimeVersion"]
        for row in report["results"]
    )
    fixtures = loads(
        (ROOT / "packages/r/conformance/_generated/source-profile-fixtures.json").read_bytes()
    )
    originals = {(row["ruleId"], row["caseId"]): row for row in fixtures["records"]}
    raw = loads((EPOCH / "work/r97-current-actuals.json").read_bytes())
    assert len(raw) == len({(row["ruleId"], row["caseId"]) for row in raw}) == 1109
    partial = 0
    for record in raw:
        key = record["ruleId"], record["caseId"]
        assert key in expected
        actual = loads(record["rawJson"])
        if key in originals:
            original = originals[key]
            exact(actual, original["expected"])
            assert bytes.fromhex(record["originalRequestUtf8Hex"]).decode() == original["request"]
        else:
            hand = loads((ROOT / expected[key]["expected"]["path"]).read_bytes())
            if "error" in hand:
                for field, value in hand["error"].items():
                    exact(actual["error"][field], value, "/error/" + field)
                partial += 1
            else:
                exact(actual, hand)
    assert (EPOCH / "installed-before.stdout").read_bytes() == (
        EPOCH / "installed-after.stdout"
    ).read_bytes()
    assert (EPOCH / "dependencies-before.stdout").read_bytes() == (
        EPOCH / "dependencies-after.stdout"
    ).read_bytes()
    receipt = {
        "rules": 97,
        "ordinaryCases": 3405,
        "scopedRawBodies": 1109,
        "numericBits": NUMBERS,
        "declaredErrorSubsets": partial,
        "reportSha256": hashlib.sha256(report_body).hexdigest(),
        "currentDigest": report["corpusDigest"],
        "candidateCalls": 0,
        "historical2296RawNotClaimed": True,
    }
    (OUT / "saved-review.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("Parent saved R97/3405 and scoped1109 raw bodies PASS", NUMBERS, "numeric fields")


if __name__ == "__main__":
    main()
