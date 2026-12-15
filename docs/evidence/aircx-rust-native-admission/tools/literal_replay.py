"""Literal corpus expansion + strict replay comparator; no detector arithmetic."""

import copy
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path("/tmp/oba-aircx-operative-goldens-20261215")
NUMERIC_FIELDS = {"value", "canonicalValue", "nominalSourceValue", "effectiveWireValue"}


def read_cases():
    manifest = ROOT / "manifest.json"
    assert (
        hashlib.sha256(manifest.read_bytes()).hexdigest()
        == "1294c025a2437def1cb2f9576d3d7290a0209315da569e108a58d39834ca7d3d"
    )
    data = json.loads(manifest.read_text())
    for name, sha in data["files"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name
    result = []
    for f in sorted((ROOT / "cases").glob("*/case.json")):
        case = json.loads(f.read_text())
        rows = []
        for block in case["input"]["blocks"]:
            start, step = int(block["startMicroseconds"]), int(block["stepMicroseconds"])
            for i in range(block["repeat"]):
                rows.append(
                    {
                        "epochMicroseconds": str(start + i * step),
                        "values": copy.deepcopy(block["values"]),
                    }
                )
        request = {
            "conditionId": case["conditionId"],
            "frame": {"columns": case["input"]["columns"], "rows": rows},
            "aircx_binding": case["binding"],
            "parameters": case["parameters"],
        }
        packed = json.loads((f.parent / "expected.json").read_text())
        expected = packed["envelope"]
        assert packed["encoding"] == "rle-observations"
        observations = []
        for block in packed["observationBlocks"]:
            observations.extend(copy.deepcopy(block["value"]) for _ in range(block["repeat"]))
        assert len(observations) == len(rows)
        for row, observation in zip(rows, observations):
            observation["timestampMicros"] = row["epochMicroseconds"]
        expected["observationEligibility"] = observations
        result.append((case["id"], request, expected))
    assert len(result) == 454
    return result


def differences(actual, expected, path=""):
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return [(path, "type", actual, expected)]
        out = []
        for key in sorted(set(actual) | set(expected)):
            p = path + "/" + key.replace("~", "~0").replace("/", "~1")
            if key not in actual or key not in expected:
                out.append(
                    (p, "keyset", actual.get(key, "<MISSING>"), expected.get(key, "<MISSING>"))
                )
            else:
                out.extend(differences(actual[key], expected[key], p))
        return out
    if isinstance(expected, list):
        if not isinstance(actual, list):
            return [(path, "type", actual, expected)]
        if len(actual) != len(expected):
            return [(path, "length", len(actual), len(expected))]
        out = []
        for i, (a, e) in enumerate(zip(actual, expected)):
            out.extend(differences(a, e, path + "/" + str(i)))
        return out
    if path.rsplit("/", 1)[-1] in NUMERIC_FIELDS:
        if (
            isinstance(actual, bool)
            or isinstance(expected, bool)
            or not isinstance(actual, (int, float))
            or not isinstance(expected, (int, float))
        ):
            return [(path, "numeric_type", actual, expected)]
        if struct.pack(">d", float(actual)) != struct.pack(">d", float(expected)):
            return [(path, "f64_bits", actual, expected)]
        return []
    if type(actual) is not type(expected):
        return [(path, "type", actual, expected)]
    return [] if actual == expected else [(path, "value", actual, expected)]
