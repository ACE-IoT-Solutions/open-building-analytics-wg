"""Compare independent observed captures; never produce golden expectations."""

import argparse
import hashlib
import json
import struct
from pathlib import Path


def exact(left, right, path=""):
    if isinstance(left, bool) or isinstance(right, bool):
        assert type(left) is type(right) and left == right, path
    elif isinstance(left, (int, float)) and isinstance(right, (int, float)):
        assert struct.pack(">d", left) == struct.pack(">d", right), path
    elif isinstance(left, dict) and isinstance(right, dict):
        assert left.keys() == right.keys(), path
        for key in left:
            exact(left[key], right[key], f"{path}/{key}")
    elif isinstance(left, list) and isinstance(right, list):
        assert len(left) == len(right), path
        for index, (a, b) in enumerate(zip(left, right, strict=True)):
            exact(a, b, f"{path}/{index}")
    else:
        assert type(left) is type(right) and left == right, path


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("rust", type=Path)
    parser.add_argument("python", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    rust = json.loads(args.rust.read_text())
    python = json.loads(args.python.read_text())["results"]

    def keyed(rows):
        return {(row["ruleId"], row["caseId"]): row["output"] for row in rows}

    left, right = keyed(rust), keyed(python)
    assert len(left) == len(rust) == len(right) == len(python) == 351
    assert left.keys() == right.keys()
    for key in sorted(left):
        assert set(left[key]) == {"raw", "confirmed", "diagnostics", "timeline", "summary"}
        exact(left[key], right[key], "/".join(key))
    receipt = {
        "scope": "Observed captures only, independent golden cases remain authoritative",
        "cases": 351,
        "fields": ["raw", "confirmed", "diagnostics", "timeline", "summary"],
        "comparison": "Exact shapes/types/Boolean/null/text and binary64 bits including signed zero",
        "status": "pass",
        "captures": {
            name: {
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
            for name, path in [("rust", args.rust), ("python", args.python)]
        },
    }
    args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
