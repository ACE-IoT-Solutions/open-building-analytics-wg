"""Saved-data checks only: no NumPy/pandas, actor or opaque-return imports."""
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent


def strict(actual, expected):
    if type(actual) is not type(expected):
        return False
    if type(expected) is dict:
        return actual.keys() == expected.keys() and all(strict(actual[k], v) for k, v in expected.items())
    if type(expected) is list:
        return len(actual) == len(expected) and all(strict(a, e) for a, e in zip(actual, expected, strict=True))
    return actual == expected


def main():
    freeze = json.loads((ROOT / "launch-before.json").read_bytes())
    for name, sha in freeze["sourcePins"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name
    controls = json.loads((ROOT / "numeric-diff-precall.json").read_bytes())["controls"]
    rows = [json.loads(line) for line in (ROOT / "first/actual-first.jsonl").read_text().splitlines()]
    assert [r["id"] for r in rows] == [c["id"] for c in controls]
    assert len(rows) == len({r["id"] for r in rows}) == 12
    numeric_storage = object_storage = declared = observations = 0
    for row, case in zip(rows, controls, strict=True):
        assert "exception" not in row and row["warnings"] == []
        assert row["inputStorageUnchanged"] is True
        assert strict(row["inputStorage"], row["inputStorageAfter"])
        for phase in ("input", "diff", "abs"):
            storage = row[phase + "Storage"]
            cells = row[phase + "Cells"]
            values = row[phase]["values"]
            assert len(cells) == len(values) == storage["shape"][0]
            assert all(type(c["class"]) is str and c["class"] for c in cells)
            for cell, value in zip(cells, values, strict=True):
                assert strict({k: cell[k] for k in value}, value)
                if "floatBits" in cell:
                    assert len(cell["floatBits"]) == (8 if storage["dtype"] == "float32" else 16)
            if storage["kind"] == "O":
                assert storage["bytesHex"] is None
                assert storage["reason"] == "Object storage contains pointers, not numeric values"
                object_storage += 1
            else:
                raw = bytes.fromhex(storage["bytesHex"])
                size = storage["itemsize"]
                assert len(raw) == size * len(cells)
                marker = storage["dtypeString"][0]
                little = marker == "<" or marker == "|" or marker == "=" and __import__("sys").byteorder == "little"
                for pos, cell in enumerate(cells):
                    block = raw[pos * size:(pos + 1) * size]
                    if storage["kind"] == "f":
                        actual_bits = block[::-1].hex() if little else block.hex()
                        assert actual_bits == cell["floatBits"]
                    elif storage["kind"] in ("i", "u"):
                        number = int.from_bytes(block, "little" if little else "big", signed=storage["kind"] == "i")
                        assert cell["kind"] == "int" and str(number) == cell["value"]
                    elif storage["kind"] == "b":
                        assert cell["kind"] == "bool" and bool(int.from_bytes(block)) is cell["value"]
                    else:
                        raise AssertionError(storage)
                numeric_storage += 1
        if case.get("policy") == "observe-only":
            assert row["policy"] == "observe-only"
            observations += 1
            continue
        for phase in ("diff", "abs"):
            if phase + "Bits" in case:
                expected = [
                    {"kind": "NaN"} if bits is None else {"kind": "float", "bits": bits}
                    for bits in case[phase + "Bits"]
                ]
            else:
                expected = [
                    {"kind": "NaN"} if v is None else {"kind": "bool", "value": v}
                    if type(v) is bool else {"kind": "int", "value": str(v)}
                    for v in case[phase]
                ]
            assert strict(row[phase], {"dtype": case["diffDtype"], "values": expected})
        declared += 1
    assert (declared, observations, numeric_storage, object_storage) == (10, 2, 34, 2)
    assert json.loads((ROOT / "exit.json").read_bytes()) == {"exitCode": 0}
    assert json.loads((ROOT / "first/complete.json").read_bytes()) == {"calls": 12, "declaredPass": 10, "unassertedObservations": 2}
    post = json.loads((ROOT / "first/post.json").read_bytes())
    assert post["dependenciesZeroDrift"] is True
    assert strict(post["numpyErrorsBefore"], post["numpyErrorsAfter"])
    assert post["numpyErrorsUnchanged"] is True
    assert all(json.loads((ROOT / "post-custody.json").read_bytes()).values())
    receipt = {
        "scope": "Saved-only twelve original-library components; no scientific replay",
        "rows": 12, "declaredPass": declared, "unassertedObservations": observations,
        "numericStoragePayloadsVerified": numeric_storage,
        "objectPayloadsVerifiedWithoutPointerBytes": object_storage,
        "allExpectedComparisonsStrictPrimitiveKinds": True,
        "numpyErrorsUnchangedWithoutReset": True,
        "launchBeforeSha256": hashlib.sha256((ROOT / "launch-before.json").read_bytes()).hexdigest(),
        "actualFirstSha256": hashlib.sha256((ROOT / "first/actual-first.jsonl").read_bytes()).hexdigest(),
    }
    (ROOT / "saved-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
