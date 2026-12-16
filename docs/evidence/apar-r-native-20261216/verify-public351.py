"""Strict saved-output comparison; never imports or invokes a scientific implementation."""

import argparse
import hashlib
import json
import struct
from pathlib import Path


def load(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise AssertionError(f"duplicate key {key}")
            result[key] = value
        return result

    return json.loads(path.read_bytes(), object_pairs_hook=pairs)


def compare(actual, expected, path):
    if isinstance(expected, dict):
        assert isinstance(actual, dict), (path, "object kind")
        assert actual.keys() == expected.keys(), (path, "object keys")
        for key in expected:
            compare(actual[key], expected[key], path + "/" + key)
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), (
            path,
            "array shape",
        )
        for i, (left, right) in enumerate(zip(actual, expected, strict=True)):
            compare(left, right, f"{path}/{i}")
    elif type(expected) in (float, int):
        assert type(actual) in (float, int), (path, "number kind")
        assert struct.pack(">d", float(actual)) == struct.pack(">d", float(expected)), (
            path,
            "binary64",
            actual,
            expected,
        )
    else:
        assert type(actual) is type(expected) and actual == expected, (
            path,
            "literal kind/value",
            actual,
            expected,
        )


def index(rows):
    result = {}
    for row in rows:
        key = (row["ruleId"], row["caseId"])
        assert key not in result, (key, "duplicate identity")
        result[key] = row["output"]
    assert len(result) == 351
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "actual", "sidecar", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    assert not args.out.exists()
    progress = args.out.with_suffix(".cases.jsonl")
    stream = progress.open("x")
    report = {"status": "running", "completed": 0}
    try:
        rows = load(args.actual)
        assert all(set(row) == {"ruleId", "caseId", "output"} for row in rows)
        actual = index(rows)
        sidecar = [json.loads(line) for line in args.sidecar.read_bytes().splitlines()]
        compare(sidecar, rows, "exclusive-sidecar-vs-completed-array")
        directory = args.root / "docs/evidence/apar-r-native-20261216/_generated"
        python_path = directory / "python-frozen351.json"
        rust_path = directory / "rust-frozen351.json"
        python_rows = load(python_path)["results"]
        python = index(python_rows)
        rust = index(load(rust_path))
        goldens = {}
        for path in sorted((args.root / "rules/apar").glob("*/vectors/*/case.json")):
            case = load(path)
            key = ("apar." + path.parents[2].name, case["id"])
            assert key not in goldens
            expected_path = path.with_name("expected.json")
            goldens[key] = load(expected_path)
        assert len(goldens) == 351
        assert actual.keys() == python.keys() == rust.keys() == goldens.keys()
        for key in sorted(actual):
            output = actual[key]
            assert set(output) == {
                "raw",
                "confirmed",
                "summary",
                "diagnostics",
                "timeline",
            }
            for field in ("raw", "confirmed", "summary"):
                compare(
                    output[field], goldens[key][field], f"{key}/independent/{field}"
                )
            compare(output, python[key], f"{key}/python-five-field-regression")
            compare(output, rust[key], f"{key}/rust-five-field-regression")
            stream.write(json.dumps({"identity": key, "status": "pass"}) + "\n")
            stream.flush()
            report["completed"] += 1
        report.update(
            status="pass",
            independentGoldenFields=["raw", "confirmed", "summary"],
            fullFiveFieldRegressionAuthorities=["frozen Python", "frozen Rust"],
        )
        report["inputs"] = {
            str(path): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (args.actual, args.sidecar, python_path, rust_path)
        }
    except Exception as error:
        report.update(status="fail", firstFailure=repr(error))
        raise
    finally:
        stream.close()
        with args.out.open("x") as target:
            json.dump(report, target, indent=2)
            target.write("\n")


if __name__ == "__main__":
    main()
