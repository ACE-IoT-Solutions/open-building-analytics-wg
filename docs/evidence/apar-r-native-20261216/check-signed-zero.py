"""Verify saved actual R writer tokens using standard json, never an FDD evaluator."""

import argparse
import hashlib
import json
import struct
from pathlib import Path


def check_value(token: str, expected: dict[str, str]) -> dict[str, str]:
    value = json.loads(token)
    assert type(value).__name__ == expected["expectedPythonType"]
    assert struct.pack(">d", float(value)).hex() == expected["expectedBinary64Hex"]
    return {
        "token": token,
        "pythonType": type(value).__name__,
        "binary64Hex": struct.pack(">d", float(value)).hex(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--r-receipt", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assert not args.out.exists(), "preserve first proof; output already exists"
    controls = json.loads(args.controls.read_bytes())
    receipt = json.loads(args.r_receipt.read_bytes())
    assert receipt["status"] == "pass"
    actual = receipt["writerCrossParserTokens"]
    expected = controls["controls"]
    assert len(actual) == len(expected) == 3
    assert len({row["id"] for row in actual}) == len(actual)
    expected_by_id = {row["id"]: row for row in expected}
    assert {row["id"] for row in actual} == set(expected_by_id)
    results = []
    for row in actual:
        assert set(row) == {"id", "token"}
        case = expected_by_id[row["id"]]
        assert row["token"] == case["expectedWriterToken"]
        results.append({"id": row["id"], **check_value(row["token"], case)})
    staged = check_value(
        controls["stagedDemonstration"]["token"], controls["stagedDemonstration"]
    )
    report = {
        "status": "pass",
        "scope": "saved actual R writer tokens",
        "stagedDemonstration": staged,
        "results": results,
        "inputs": {
            str(path): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (args.controls, args.r_receipt)
        },
    }
    args.out.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
