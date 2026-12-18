"""Saved JSON/bit comparison only; no binary or scientific-library imports."""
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


def scalar(cell):
    kind = cell["variant"]
    if kind == "Missing":
        assert cell.keys() == {"variant"}
        return {"kind": "NaN"}
    if kind == "Boolean":
        assert cell.keys() == {"variant", "value"} and type(cell["value"]) is bool
        return {"kind": "bool", "value": cell["value"]}
    if kind == "Integer":
        assert cell.keys() == {"variant", "decimal"}
        return {"kind": "int", "value": cell["decimal"]}
    assert kind in ("Float32", "Float64") and cell.keys() == {"variant", "bits"}
    width = 32 if kind == "Float32" else 64
    bits = int(cell["bits"], 16)
    assert len(cell["bits"]) == width // 4
    fraction = 23 if width == 32 else 52
    mask = 255 if width == 32 else 2047
    if (bits >> fraction) & mask == mask and bits & ((1 << fraction) - 1):
        return {"kind": "NaN"}
    return {"kind": "float", "bits": cell["bits"]}


def expected_jump(cell):
    value = scalar(cell)
    if value["kind"] == "NaN":
        return {"variant": "None"}
    if cell["variant"] == "Integer":
        assert cell["decimal"] in ("0", "1")
        bits = "0000000000000000" if cell["decimal"] == "0" else "3ff0000000000000"
    elif cell["variant"] == "Float32":
        bits = struct.pack(">d", struct.unpack(">f", bytes.fromhex(cell["bits"]))[0]).hex()
    else:
        assert cell["variant"] == "Float64"
        bits = cell["bits"]
    return {"variant": "Some", "bits": bits}


def rows(phase):
    path = ROOT / "first" / phase
    assert json.loads((path / "exit.json").read_bytes()) == {"exitCode": 0}
    assert all(json.loads((path / "before-custody.json").read_bytes()).values())
    assert all(json.loads((path / "post-custody.json").read_bytes()).values())
    assert (path / "stderr").read_bytes() == b""
    return [json.loads(line.split("\t", 1)[1]) for line in (path / "stdout").read_text().splitlines()
            if line.startswith("OBA_SENSOR_NUMERIC_DIFF_ACTUAL\t")]


def main():
    freeze = json.loads((ROOT / "launch-before.json").read_bytes())
    for name, pin in freeze["pins"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == pin, name
    control_path = Path("/tmp/oba-oa1-contract-draft-20261216/packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/data/numeric-diff-stage-controls.json")
    assert hashlib.sha256(control_path.read_bytes()).hexdigest() == freeze["controlSha256"]
    packet = json.loads(control_path.read_bytes())
    actual = rows("source-projections")
    assert len(actual) == 23
    assert [r["caseId"] for r in actual] == [c["id"] for c in packet["cases"]]
    for row, case in zip(actual, packet["cases"], strict=True):
        assert row.keys() == {"caseId", "result"}
        result = row["result"]
        assert result.keys() == {"variant", "rows", "dtype", "differences", "absolute", "absolute_jumps"}
        assert result["variant"] == "Ok" and strict(result["rows"], case["rows"])
        dtype = {"Object": "object", "Float32": "float32", "Float64": "float64"}[result["dtype"]]
        for raw, expected in (("differences", "diff"), ("absolute", "abs")):
            assert strict({"dtype": dtype, "values": [scalar(c) for c in result[raw]]}, case["expected"][expected]), case["id"]
        assert strict(result["absolute_jumps"], {"variant": "Ok", "values": [expected_jump(c) for c in result["absolute"]]}), case["id"]
    invariants = rows("private-invariants")
    errors = [("Position", 1), ("SelectedMissing", 0), ("SelectedNaN", 0),
              ("Storage", 0), ("Storage", 0), ("ExtensionStorageNeedsOwner", None)]
    assert [r["caseId"] for r in invariants] == packet["privateInvariantErrors"]
    for row, (variant, index) in zip(invariants, errors, strict=True):
        error = {"variant": variant}
        if index is not None:
            error["row"] = index
        assert strict(row["result"], {"variant": "Err", "error": error})
    assert json.loads((ROOT / "first/complete.json").read_bytes())["nativeStageRecords"] == 29
    receipt = {
        "scope": "Saved-only private numeric-stage/full-return comparison; no test replay",
        "successfulFullResults": 23, "privateFullErrors": 6,
        "originalSourceComponentProjections": 12, "additionalHandCases": 11,
        "originalHandTenAndObservationTwoAttributionUnchanged": True,
        "allRowsDtypesDifferencesAbsoluteAndJumpsCompared": True,
        "strictJsonPrimitiveKinds": True,
        "compiledBinarySha256": freeze["executionCopySha256"],
        "launchBeforeSha256": hashlib.sha256((ROOT / "launch-before.json").read_bytes()).hexdigest(),
    }
    (ROOT / "saved-review-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
