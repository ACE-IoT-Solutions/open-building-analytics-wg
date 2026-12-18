"""Saved JSON/bit checks only; no Source/library/native imports or executions."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def strict(actual, expected):
    if type(actual) is not type(expected):
        return False
    if type(expected) is dict:
        return actual.keys() == expected.keys() and all(strict(actual[k], v) for k, v in expected.items())
    if type(expected) is list:
        return len(actual) == len(expected) and all(strict(a, b) for a, b in zip(actual, expected, strict=True))
    return actual == expected


def missing_bits(bits):
    number = int(bits, 16)
    return (number >> 52) & 2047 == 2047 and number & ((1 << 52) - 1) != 0


def cells(values):
    result = []
    for cell in values:
        if cell["variant"] == "Missing":
            assert cell.keys() == {"variant"}
            result.append(None)
        else:
            assert cell.keys() == {"variant", "bits"} and cell["variant"] == "Float64"
            assert len(cell["bits"]) == 16
            result.append(None if missing_bits(cell["bits"]) else cell["bits"])
    return result


def main():
    freeze = json.loads((ROOT / "launch-before.json").read_bytes())
    for name, pin in freeze["pins"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == pin, name
    control = Path("/tmp/oba-oa1-contract-draft-20261216/packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/data/spike-history-controls.json")
    assert hashlib.sha256(control.read_bytes()).hexdigest() == freeze["controlSha256"]
    cases = json.loads(control.read_bytes())["controls"]
    output = ROOT / "first/spike-history-eight"
    assert json.loads((output / "exit.json").read_bytes()) == {"exitCode": 0}
    assert (output / "stderr").read_bytes() == b""
    for when in ("before", "post"):
        assert all(json.loads((output / (when + "-custody.json")).read_bytes()).values())
    rows = [json.loads(line.split("\t", 1)[1]) for line in (output / "stdout").read_text().splitlines()
            if line.startswith("OBA_SENSOR_SPIKE_HISTORY_ACTUAL\t")]
    expected_members = [(c["id"], p) for c in cases for p in ("frame", "numeric", "prepare")]
    assert [(r["caseId"], r["phase"]) for r in rows] == expected_members
    assert len(rows) == 24
    for index, case in enumerate(cases):
        frame, numeric, prepared = [r["result"] for r in rows[index * 3:index * 3 + 3]]
        assert frame["variant"] == "Ok" and frame["construction"] == "Owned"
        assert frame["index"]["variant"] == "Ok"
        assert frame["columns"][0]["name"] == "measurement"
        assert frame["columns"][0]["dtype"] == "float64"
        assert numeric["variant"] == "Ok" and numeric["dtype"] == "Float(64)" and numeric["nullable"] is False
        assert len(numeric["values"]) == len(case["values"])
        expected = case["expected"]
        if expected["kind"] == "NoValid":
            assert strict(prepared, {"variant": "Ok", "prepared": "NoValid"})
        elif expected["kind"] == "Ready":
            assert prepared.keys() == {"variant", "prepared", "rows", "numeric", "gapSeconds"}
            assert prepared["variant"] == "Ok" and prepared["prepared"] == "Ready"
            assert strict(prepared["rows"], expected["rows"])
            if expected["diffBits"] is None:
                assert prepared["numeric"] is None
            else:
                inner = prepared["numeric"]
                assert inner.keys() == {"rows", "dtype", "differences", "absolute"}
                assert inner["dtype"] == "Float64" and strict(inner["rows"], expected["rows"])
                assert strict(cells(inner["differences"]), expected["diffBits"])
                assert strict(cells(inner["absolute"]), expected["absBits"])
            gaps = prepared["gapSeconds"]
            projection = None if gaps is None else [None if missing_bits(bits) else bits for bits in gaps]
            assert strict(projection, expected["gapBits"])
        elif expected["kind"] == "ScalarConditional":
            assert strict(prepared, {"variant": "Err", "error": {"variant": "ScalarConditional"}})
        else:
            assert expected["kind"] == "GapAdditionOverflow"
            assert strict(prepared, {"variant": "Err", "error": {
                "variant": "Gap", "inner": {"variant": "Arithmetic", "error": {
                    "variant": "AdditionOverflow", "row": expected["row"],
                }},
            }})
    receipt = {
        "scope": "Saved-only private SPIKE history8/24result proof; no replay/fullsensor claim",
        "stageResults": 8, "frameSetupResults": 8, "numericSetupResults": 8,
        "strictRowDtypeDiffAbsGapBitAndErrorComparisons": True,
        "sourceErrorAttributionSeparateFromTypedNativeErrors": True,
        "controlSha256": freeze["controlSha256"],
        "launchBeforeSha256": hashlib.sha256((ROOT / "launch-before.json").read_bytes()).hexdigest(),
        "rawStdoutSha256": hashlib.sha256((output / "stdout").read_bytes()).hexdigest(),
    }
    (ROOT / "saved-review-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
