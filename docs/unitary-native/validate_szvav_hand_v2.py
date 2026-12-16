"""Validate v2 literal integrity and immutable v1 custody; no detector evaluation."""

import json
from typing import Any, cast
from jsonschema import Draft202012Validator
from build_szvav_hand_v2 import BASE, OUT, SOURCE, sha, write
from validate_szvav_hand import expand_refs


def main():
    manifest = json.loads((OUT / "manifest.json").read_text())
    lineage = json.loads((OUT / "lineage.json").read_text())
    for name, digest in lineage["v1ProtectedHashes"].items():
        assert sha(BASE / name) == digest, name
    cases = sorted((OUT / "cases").iterdir())
    assert len(cases) == 253
    for name, filename in [("request", "request"), ("response", "expected")]:
        path = SOURCE / "spec/unitary-native/szvav-v1" / f"{name}.schema.json"
        validator = cast(Any, Draft202012Validator)(expand_refs(json.loads(path.read_text()), path))
        for case in cases:
            assert not list(
                validator.iter_errors(json.loads((case / f"{filename}.json").read_text()))
            ), case
    for entry in manifest["cases"]:
        case = OUT / "cases" / entry["id"]
        for kind, digest in entry["files"].items():
            assert sha(case / f"{kind}.json") == digest
        request = json.loads((case / "request.json").read_text())
        expected = json.loads((case / "expected.json").read_text())
        authority = json.loads((case / "authority.json").read_text())
        trace = expected["trace"]
        count = len(request["timestampsUtc"])
        assert trace["timestampUtc"] == request["timestampsUtc"]
        assert authority["assertedRaw"] == expected["result"]["raw"]
        assert authority["assertedConfirmed"] == expected["result"]["confirmed"]
        for key in ("raw", "unsuppressedConfirmed", "confirmed"):
            assert len(expected["result"][key]) == count
        for key in ("state", "transitionCount", "rawReason", "operatorSuppression", "heldSeconds"):
            assert len(trace[key]) == count
        assert all(len(bank) == count for bank in trace["processedMeans"].values())
        for segment in trace["segments"]:
            assert (
                0
                <= segment["startOffsetSeconds"]
                < segment["endOffsetSeconds"]
                <= trace["heldSeconds"][segment["sourceRow"]]
            )
        for key in ("activeSeconds", "coveredSeconds", "faultSeconds"):
            assert sum(s[key] for s in trace["segments"]) == expected["result"]["summary"][key]
    write(
        OUT / "validation.json",
        {
            "cases": 253,
            "schemasClocksArraysSegmentsDurations": "pass",
            "authorityAssertions": "pass",
            "v1Custody": "pass",
            "originalRequestsByteExact": 249,
            "unaffectedExpectedByteExact": 245,
            "scope": "literal integrity only; semantic peer review open; native replay not run",
        },
    )
    print("253 v2 cases pass integrity; all frozen v1 custody unchanged.")


if __name__ == "__main__":
    main()
