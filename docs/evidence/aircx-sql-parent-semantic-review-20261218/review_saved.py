"""Parent saved-only review; never imports or executes a candidate evaluator."""

import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("_generated")
ARCHIVE = Path("/tmp/oba-aircx-sql-portable-20261218/aircx-sql-private-proof.tar.gz")
AUTHORITY = "cf7b67e80938a7cc7fde54a1bb944213ca13bf97"
ARCHIVE_SHA = "a388db08ee3aaa623e3cf93124e4ad8787dad841d9604b85519e7c718446831b"
NUMERIC = {"value", "canonicalValue", "nominalSourceValue", "effectiveWireValue"}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def expand_case(case):
    if "rows" in case["input"]:
        return case["input"]
    source = case["input"]
    rows = []
    for block in source["blocks"]:
        for i in range(block["repeat"]):
            rows.append(
                {
                    "epochMicroseconds": str(
                        int(block["startMicroseconds"]) + i * int(block["stepMicroseconds"])
                    ),
                    "values": block["values"],
                }
            )
    return {"columns": source["columns"], "rows": rows}


def expand_expected(value, frame):
    if "encoding" not in value:
        return value
    assert value["encoding"] == "rle-observations"
    result = value["envelope"]
    if "error" in result:
        return result
    observations = []
    for block in value["observationBlocks"]:
        for _ in range(block["repeat"]):
            observation = dict(block["value"])
            row = frame["rows"][len(observations)]
            # The frozen RLE source uses literal microticks, not native clock conversion.
            observation["timestampMicros"] = row["epochMicroseconds"]
            observations.append(observation)
    assert len(observations) == len(frame["rows"])
    result["observationEligibility"] = observations
    return result


def compare(actual, expected, path, counts):
    counts["nodes"] += 1
    if type(expected) is dict:
        assert type(actual) is dict and actual.keys() == expected.keys(), path
        for key in expected:
            compare(actual[key], expected[key], path + "/" + key, counts)
    elif type(expected) is list:
        assert type(actual) is list and len(actual) == len(expected), path
        for i, item in enumerate(expected):
            compare(actual[i], item, path + "/" + str(i), counts)
    elif path.rsplit("/", 1)[-1] in NUMERIC and type(expected) in (int, float):
        assert type(actual) in (int, float), path
        bits = struct.pack(">d", float(expected))
        assert struct.pack(">d", float(actual)) == bits, path
        counts["numericBits"] += 1
        counts["negativeZeros"] += bits == bytes.fromhex("8000000000000000")
    else:
        assert type(actual) is type(expected) and actual == expected, path


def main():
    assert digest(ARCHIVE.read_bytes()) == ARCHIVE_SHA
    cases = sorted(ROOT.glob("rules/aircx/*/vectors/*/case.json"))
    assert len(cases) == 454
    source_pins = []
    expected_by_id = {}
    cat = subprocess.Popen(
        ["git", "cat-file", "--batch"],
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert cat.stdin is not None and cat.stdout is not None
    for path in cases:
        pair = []
        for member in [path, path.with_name("expected.json")]:
            relative = member.relative_to(ROOT).as_posix()
            cat.stdin.write((AUTHORITY + ":" + relative + "\n").encode())
            cat.stdin.flush()
            header = cat.stdout.readline().split()
            assert len(header) == 3 and header[1] == b"blob", relative
            raw = cat.stdout.read(int(header[2]))
            assert cat.stdout.read(1) == b"\n"
            assert member.read_bytes() == raw, relative
            pair.append(json.loads(raw))
            source_pins.append({"path": relative, "bytes": len(raw), "sha256": digest(raw)})
        case, expected = pair
        assert case["id"] not in expected_by_id
        expected_by_id[case["id"]] = {
            "conditionId": case["conditionId"],
            "expected": expand_expected(expected, expand_case(case)),
        }
    cat.stdin.close()
    assert cat.wait() == 0
    prefixes = {
        backend: "epochs/known-science/" + backend + "/original454/"
        for backend in ["postgres", "duckdb"]
    }
    payloads = {}
    with tarfile.open(ARCHIVE, "r|gz") as archive:
        for member in archive:
            if any(member.name.startswith(prefix) for prefix in prefixes.values()):
                assert member.isfile() and member.name not in payloads
                handle = archive.extractfile(member)
                assert handle is not None
                payloads[member.name] = handle.read()
    counts = {"nodes": 0, "numericBits": 0, "negativeZeros": 0}
    checked = []
    for backend, prefix in prefixes.items():
        ledger = [json.loads(line) for line in payloads[prefix + "ledger-first.jsonl"].splitlines()]
        assert len(ledger) == 454
        assert {row["caseId"] for row in ledger} == expected_by_id.keys()
        assert len({row["index"] for row in ledger}) == 454
        assert {row["index"] for row in ledger} == set(range(454))
        assert len([name for name in payloads if name.startswith(prefix)]) == 455
        for row in ledger:
            case_id = row["caseId"]
            original = expected_by_id[case_id]
            assert row["conditionId"] == original["conditionId"]
            raw = payloads[prefix + case_id + ".json"]
            assert digest(raw) == row["actualSha256"]
            compare(json.loads(raw), original["expected"], backend + "/" + case_id, counts)
            checked.append({"backend": backend, "caseId": case_id, "sha256": digest(raw)})
    receipt = {
        "savedOnly": True,
        "candidateImportsOrCalls": 0,
        "authority": AUTHORITY,
        "archiveSha256": ARCHIVE_SHA,
        "originalCaseExpectedFiles": len(source_pins),
        "conditions": len({v["conditionId"] for v in expected_by_id.values()}),
        "casesPerBackend": 454,
        "wholeBodies": len(checked),
        "counts": counts,
        "method": "Original Git blobs; independent RLE expansion and recursive whole-body comparison",
        "numericPolicy": "Four declared numeric fields use exact binary64; all other primitives exact type/value",
        "scope": "Saved known-selected private science only; no production admission or current report",
        "verifierSha256": digest(Path(__file__).read_bytes()),
    }
    for name, value in [
        ("source-pins.json", source_pins),
        ("bodies.json", checked),
        ("receipt.json", receipt),
    ]:
        target = OUT / name
        with target.open("x") as handle:
            json.dump(value, handle, indent=2)
            handle.write("\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
