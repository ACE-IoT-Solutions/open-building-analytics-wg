"""Review saved CW returns and reports without importing or calling an evaluator."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import jsonschema


def exact(actual, expected):
    assert type(actual) is type(expected), "JSON kind differs"
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys(), "Object members differ"
        for key in expected:
            exact(actual[key], expected[key])
    elif isinstance(expected, list):
        assert len(actual) == len(expected), "Array length differs"
        for left, right in zip(actual, expected, strict=True):
            exact(left, right)
    elif isinstance(expected, float):
        assert struct.pack(">d", actual) == struct.pack(">d", expected), "Binary64 differs"
    else:
        assert actual == expected, "Literal differs"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("epoch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.root))
    from conformance.condenser_water_protocol import membership, response_validators
    from conformance.unitary_fcu import loads

    manifest, reference = membership(args.root)
    schemas = response_validators(args.root)
    report_schema = loads((args.root / "conformance/profile-results.schema.json").read_bytes())
    receipts = {}
    for language in ("python", "rust"):
        directory = args.epoch / f"cw-{language}-first"
        report = loads((directory / "report.json").read_bytes())
        jsonschema.validate(report, report_schema)
        assert report["language"] == language and report["membershipManifest"] == reference
        before_name = "cw-before.json" if language == "python" else "rust-cw-before.json"
        before = loads((args.epoch / before_name).read_bytes())
        digest_key = "profileDigestBefore" if language == "python" else "profileDigest"
        assert report["corpusDigest"] == before[digest_key]
        diagnostics = loads(
            (
                directory / ("diagnostics.json" if language == "python" else "captures.json")
            ).read_bytes()
        )
        assert len(report["results"]) == len(diagnostics) == len(manifest["cases"]) == 21
        assert len(list((directory / "raw-first").iterdir())) == 21
        pins = []
        for position, (case, row, diagnostic) in enumerate(
            zip(manifest["cases"], report["results"], diagnostics, strict=True)
        ):
            for key in ("ruleId", "caseId"):
                assert row[key] == diagnostic[key] == case[key]
            assert row["level"] == 2 and row["pass"] is True and row["differences"] == []
            raw = directory / "raw-first" / f"{position:03}"
            body = (raw / ("actual.json" if language == "python" else "stdout.bin")).read_bytes()
            actual = loads(body)
            expected = loads((args.root / case["expected"]["path"]).read_bytes())
            schemas["diagnostic" if "error" in actual else "response"].validate(actual)
            exact(actual, expected)
            exact(actual, diagnostic["response"])
            if language == "python":
                request = (raw / "request.bin").read_bytes()
                assert hashlib.sha256(request).hexdigest() == case["request"]["sha256"]
            else:
                process = loads((raw / "process.json").read_bytes())
                assert process["exit"] == int("error" in actual)
                assert process["argv"][process["argv"].index("--rule") + 1] == case["ruleId"]
                assert len(body.splitlines()) == 1
            pins.append(
                {"caseId": case["caseId"], "actualSha256": hashlib.sha256(body).hexdigest()}
            )
        receipts[language] = {"cases": pins, "corpusDigest": report["corpusDigest"]}
    args.output.write_text(json.dumps(receipts, indent=2) + "\n")
    print("Saved full bodies, schema, numeric kinds/bits and report membership: 42 PASS")


if __name__ == "__main__":
    main()
