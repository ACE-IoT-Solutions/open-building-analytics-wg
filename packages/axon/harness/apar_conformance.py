"""Private proof namespace; compare frozen inputs, never generate expected values."""

import hashlib
import json
from pathlib import Path
import struct
from typing import Any
import uuid

from packages.axon.harness.apar_api import (
    APARError,
    IDS,
    complete,
    csv_input,
    no_nonfinite,
    parse_native,
    selected_card,
    verify_card_witness,
)
from packages.axon.harness.run import ARTIFACTS, execute_script
from packages.axon.harness.source_transport import literal

DATASET = "docs/evidence/apar-axon-private-source-20261216/_generated/cases351.json"
DATASET_SHA = "94636ac84b80f1b2fcd029c56369f9ad6a3042870659e387b3e99ed970be710c"
CAPTURE_PINS = {
    "python-frozen351.json": "23dd5087fc7b44c97ca86308284e8470a0fd950897a84d7dd2b1d722fcafbf4a",
    "rust-frozen351.json": "6a1d14e5f2560134b1b79987719b21bf52fc56055b1805bfa7618d7e7352a28b",
}


def compare(actual: Any, expected: Any, path: str = "") -> list[str]:
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            return [path + ":object-shape"]
        return [
            error
            for key in expected
            for error in compare(actual[key], expected[key], path + "/" + key)
        ]
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            return [path + ":array-shape"]
        return [
            error
            for i, value in enumerate(expected)
            for error in compare(actual[i], value, path + "/" + str(i))
        ]
    if type(expected) is bool:
        return [] if type(actual) is bool and actual is expected else [path]
    if type(expected) in (int, float):
        return (
            []
            if type(actual) in (int, float)
            and struct.pack(">d", float(actual)) == struct.pack(">d", float(expected))
            else [path]
        )
    return [] if type(actual) is type(expected) and actual == expected else [path]


def native_objects(stdout: str) -> list[tuple[dict, str]]:
    """Preserve each exact native object substring as well as decoded comparisons."""
    try:
        body = stdout.split("OBA_BEGIN\n", 1)[1].split("\nOBA_END", 1)[0]
        parsed = json.loads(body, parse_constant=no_nonfinite)
        if not isinstance(parsed, list) or any(not isinstance(value, dict) for value in parsed):
            raise ValueError("Native object array required")
        index = len(body) - len(body.lstrip())
        if body[index] != "[":
            raise ValueError("Native batch array required")
        index += 1
        records = []
        decoder = json.JSONDecoder(parse_constant=no_nonfinite)
        while True:
            while body[index].isspace():
                index += 1
            if body[index] == "]":
                if body[index + 1 :].strip():
                    raise ValueError("Trailing native JSON")
                return records
            value, end = decoder.raw_decode(body, index)
            if not isinstance(value, dict):
                raise ValueError("Native full object required")
            records.append((value, body[index:end]))
            index = end
            while body[index].isspace():
                index += 1
            if body[index] == ",":
                index += 1
            elif body[index] != "]":
                raise ValueError("Native batch delimiter")
    except (IndexError, ValueError) as error:
        raise APARError("invalid_runtime", "", "Malformed compiled APAR batch") from error


def frozen_capture(repository: Path, name: str) -> dict:
    path = repository / "docs/evidence/apar-r-native-20261216/_generated" / name
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CAPTURE_PINS.get(name):
        raise ValueError("Original pre-candidate full capture bytes differ")
    body = json.loads(raw)
    rows = body["results"] if isinstance(body, dict) else body
    result = {(row["ruleId"], row["caseId"]): row["output"] for row in rows}
    if len(rows) != 351 or len(result) != 351:
        raise ValueError("Original full capture membership differs")
    return result


def run_private_351(repository: Path, output: Path) -> dict:
    """Only actual approved physical positives can reach any vector-file read."""
    for identity in IDS:
        selected_card(repository, identity)
    verify_card_witness(repository)
    output.mkdir()
    dataset_raw = (repository / DATASET).read_bytes()
    if hashlib.sha256(dataset_raw).hexdigest() != DATASET_SHA:
        raise ValueError("Pre-candidate351 manifest bytes differ")
    dataset = json.loads(dataset_raw)
    if len(dataset) != 351 or len({(r["ruleId"], r["caseId"]) for r in dataset}) != 351:
        raise ValueError("Full351 membership required")
    python = frozen_capture(repository, "python-frozen351.json")
    rust = frozen_capture(repository, "rust-frozen351.json")
    work = []
    for row in dataset:
        files = {Path(item["path"]).name: item for item in row["files"]}
        saved = output / row["ruleId"] / row["caseId"]
        saved.mkdir(parents=True)
        for name, item in files.items():
            body = (repository / item["path"]).read_bytes()
            if hashlib.sha256(body).hexdigest() != item["sha256"]:
                raise ValueError("Original frozen input/expected drift")
            (saved / name).write_bytes(body)
        case = json.loads((saved / "case.json").read_text())
        request = {
            "ruleId": row["ruleId"],
            "params": case["params"],
            "aparBinding": case["aparBinding"],
            "streaming": False,
            "input": csv_input(saved / "input.csv"),
        }
        work.append((row, saved, request, json.loads((saved / "expected.json").read_text())))
    records = []
    for start in range(0, len(work), 20):
        chunk = work[start : start + 20]
        script = "requests: " + literal([record[2] for record in chunk]) + "\n"
        script += "results: requests.map((request) => obaAparEvaluateUtc(request))\n"
        script += 'echo("OBA_BEGIN"); echo(obaAparJson(results)); echo("OBA_END")\n'
        (output / f"batch-{start:03}.axon").write_text(script)
        label = f"apar-private-{start:03}-" + uuid.uuid4().hex
        (output / f"batch-{start:03}.invocation.json").write_text(
            json.dumps({"label": label}) + "\n"
        )
        try:
            stdout = execute_script(
                script,
                label=label,
                library=True,
                repository=repository,
                isolated_inputs=False,
                output_error_parser=parse_native,
            )
        finally:
            for suffix in ("stdout", "stderr"):
                saved = ARTIFACTS / "generated" / (label + "-" + suffix + ".log")
                if saved.is_file():
                    (output / f"batch-{start:03}.{suffix}.txt").write_bytes(saved.read_bytes())
        (output / f"batch-{start:03}.stdout.txt").write_text(stdout)
        actual = native_objects(stdout)
        if len(actual) != len(chunk):
            raise APARError("invalid_runtime", "", "Incomplete native APAR chunk")
        for (row, saved, _, expected), (value, raw) in zip(chunk, actual, strict=True):
            (saved / "actual-native.json").write_text(raw)
            complete(value)
            identity = (row["ruleId"], row["caseId"])
            errors = compare({key: value[key] for key in expected}, expected)
            errors += ["python" + error for error in compare(value, python[identity])]
            errors += ["rust" + error for error in compare(value, rust[identity])]
            record = {
                "ruleId": identity[0],
                "caseId": identity[1],
                "kind": row["kind"],
                "independentScope": "raw/confirmed/summary",
                "regressionScope": "full five-field original Python and Rust captures",
                "differences": errors,
                "pass": not errors,
                "actualSha256": hashlib.sha256(raw.encode()).hexdigest(),
            }
            records.append(record)
            (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
            if errors:
                raise ValueError("FIRST native/authority mismatch preserved: " + str(identity))
    result = {
        "schemaVersion": "oba-apar-axon-private-proof-v1",
        "candidateOnly": True,
        "globalAdmission": False,
        "cases": 351,
        "records": records,
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
