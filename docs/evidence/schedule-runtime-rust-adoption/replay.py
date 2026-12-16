"""Compare the installed CLI with independent original PostgreSQL observations."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess


def flatten(raw):
    result = bytearray()
    quoted = escaped = False
    for byte in raw:
        if quoted:
            result.append(byte)
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                quoted = False
        else:
            if byte == 34:
                quoted = True
            if byte not in (10, 13):
                result.append(byte)
    return bytes(result) + b"\n"


def equal(expected, actual, path=""):
    if isinstance(expected, dict):
        assert isinstance(actual, dict) and expected.keys() == actual.keys(), path
        for key in expected:
            equal(expected[key], actual[key], path + "/" + key)
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(expected) == len(actual), path
        for index, (left, right) in enumerate(zip(expected, actual)):
            equal(left, right, path + "/" + str(index))
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
        assert isinstance(actual, (int, float)) and not isinstance(actual, bool), path
        assert struct.pack(">d", float(expected)) == struct.pack(">d", float(actual)), path
    else:
        assert type(expected) is type(actual) and expected == actual, path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cli", type=Path)
    parser.add_argument("source_replay", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True)
    members = json.loads((args.source_replay / "selection.json").read_bytes())
    results = []
    authority_hashes = {}

    def read(path):
        body = path.read_bytes()
        authority_hashes[str(path)] = hashlib.sha256(body).hexdigest()
        return json.loads(body)

    for folder in ["sched-1", "sched-247", "sched-motor-offhrs", "short-cycle"]:
        group = [member for member in members if member["id"].startswith(folder + "/")]
        payload = b"".join(
            flatten((args.source_replay / "frozen" / member["input"]).read_bytes())
            for member in group
        )
        command = [str(args.cli), "schedule-runtime", "--rule", "openfdd." + folder]
        process = subprocess.run(command, input=payload, capture_output=True)
        (args.output / (folder + "-stdout.jsonl")).write_bytes(process.stdout)
        (args.output / (folder + "-stderr.bin")).write_bytes(process.stderr)
        lines = process.stdout.splitlines()
        assert len(lines) == len(group) and process.stderr == b"", (folder, process.stderr)
        assert process.returncode == 1, (folder, process.returncode)
        for member, line in zip(group, lines):
            request_path = args.source_replay / "frozen" / member["input"]
            read(request_path)  # Pin even syntactically refused request bytes.
            try:
                request = json.loads(
                    request_path.read_bytes(),
                    parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)),
                )
            except ValueError:
                request = {}
            answer = read(args.source_replay / "frozen" / member["answer"])["expectation"]
            expected = {
                "profile": "openfdd-schedule-runtime-pg17.12-source-v1",
                "ruleId": request.get("ruleId"),
            }
            if answer["kind"] == "adapter_error":
                expected["error"] = answer["error"]
            else:
                original = read(
                    args.source_replay
                    / "source-observations"
                    / member["id"]
                    / "first-original.json"
                )
                expected["equipmentId"] = request["equipment"]["id"]
                expected["summary"] = {
                    column: float(value)
                    if value is not None and oid in (20, 21, 23, 700, 701, 1700)
                    else value
                    for column, oid, value in zip(
                        original["columns"], original["typeOids"], original["rows"][0]
                    )
                    if column != "equipment_id"
                }
                if "traceExactRationals" in answer:
                    rows = read(
                        args.source_replay
                        / "source-observations"
                        / member["id"]
                        / "first-trace.json"
                    )["rows"]
                else:
                    rows = read(
                        args.supplement
                        / "observations/cases"
                        / member["id"]
                        / "first-trace-lexemes.json"
                    )["rows"]
                expected["trace"] = {
                    "timestampUtc": request["timestampsUtc"],
                    "raw": [bool(int(row[1])) for row in rows],
                    "confirmed": [bool(int(row[2])) for row in rows],
                    "heldSeconds": [float(row[3]) for row in rows],
                    "countedSeconds": [float(row[4]) for row in rows],
                }
            actual = json.loads(line)
            try:
                equal(expected, actual)
                differences = []
            except AssertionError as failure:
                differences = [str(failure)]
            results.append(
                {
                    "id": member["id"],
                    "pass": not differences,
                    "differences": differences,
                    "kind": answer["kind"],
                }
            )
    receipt = {
        "scope": "external physical positive metadata overlay only; no capability promotion",
        "authority": "original PostgreSQL 17.12 summaries and all395 full traces plus130 frozen adapter refusals",
        "pass": sum(row["pass"] for row in results),
        "fail": sum(not row["pass"] for row in results),
        "results": results,
        "sourceAuthoritySha256": authority_hashes,
    }
    (args.output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(receipt["pass"], receipt["fail"])
    assert receipt["pass"] == 525 and receipt["fail"] == 0


if __name__ == "__main__":
    main()
