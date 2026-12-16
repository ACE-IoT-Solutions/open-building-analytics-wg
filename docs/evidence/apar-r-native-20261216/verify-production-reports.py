"""Validate saved normal R reports; never evaluates scientific rules."""

import argparse
import hashlib
import json
from pathlib import Path

import jsonschema


def load(path):
    def unique(items):
        result = {}
        for key, value in items:
            assert key not in result, (path, "duplicate object key", key)
            result[key] = value
        return result

    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--reports", type=Path, nargs=2, required=True)
    parser.add_argument("--digest", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assert not args.out.exists()
    folders = [(f"g36.mzvav.fc{i:02}", f"g36.mzvav/fc{i:02}") for i in range(1, 16)]
    folders += [("oba.sensor.flatline", "oba/sensor-flatline")]
    folders += [(f"openfdd.fc{i}", f"openfdd/fc{i}") for i in range(1, 16)]
    folders += [(f"apar.r{i:02}", f"apar/r{i:02}") for i in range(1, 29)]
    expected = set()
    counts = {}
    for rule, folder in folders:
        cases = sorted((args.root / "rules" / folder / "vectors").rglob("case.json"))
        assert cases, rule
        counts[rule] = len(cases)
        for case in cases:
            key = (rule, load(case)["id"])
            assert key not in expected, key
            expected.add(key)
    assert len(counts) == 59 and len(expected) == 1769
    reports = []
    schema = load(args.root / "conformance/results.schema.json")
    for path, version in zip(args.reports, ("4.6.2", "4.5.3"), strict=True):
        data = load(path)
        jsonschema.validate(data, schema)
        assert data["language"] == "r" and data["corpusDigest"] == args.digest
        actual = set()
        for row in data["results"]:
            key = (row["ruleId"], row["caseId"])
            assert key not in actual, key
            actual.add(key)
            assert (
                row["pass"] is True and row["differences"] == [] and row["level"] == 2
            ), key
            assert row["runtimeVersion"].startswith("R version " + version + " "), key
            assert row["implementationVersion"] == "0.1.0", key
        assert actual == expected and len(data["results"]) == 1769
        reports.append(
            {
                "path": str(path),
                "version": version,
                "cases": len(actual),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
    with args.out.open("x") as stream:
        json.dump(
            {
                "status": "pass",
                "scope": "Saved schema/membership/runtime/digest/pass evidence; no scientific replay",
                "reports": reports,
                "ruleCounts": counts,
                "total": len(expected),
                "corpusDigest": args.digest,
            },
            stream,
            indent=2,
        )
        stream.write("\n")


if __name__ == "__main__":
    main()
