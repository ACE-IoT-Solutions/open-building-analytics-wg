"""Original boundary/CSV/domain controls; transport projections only, never foreign science."""

import json
from pathlib import Path
import struct

from packages.axon.harness.apar_api import APARError, csv_input
from packages.axon.harness.apar_conformance import compare
from packages.axon.harness.apar_controls import emit, execute
from packages.axon.harness.source_transport import literal


def run_boundaries(repository: Path, output: Path) -> dict:
    output.mkdir()
    rows = json.loads(
        (repository / "docs/evidence/apar-intake/boundary-addendum/operands.json").read_text()
    )["cases"]
    records = []
    for row in rows:
        # IEEE source hex is transported to the exact round-trip decimal, no rule arithmetic.
        command = float.fromhex(row["commandHex"])
        allowance = float.fromhex(row["allowanceHex"])
        data = {"command": command, "allowance": allowance}
        expression = '{commandBits:obaSourceFloatHex(data["command"]),allowanceBits:obaSourceFloatHex(data["allowance"]),comparison:obaAparFullCommand(data["command"],data["allowance"])}'
        actual = execute(repository, output, row["id"], emit(expression, "data: " + literal(data)))
        expected = {
            "commandBits": struct.pack(">d", command).hex(),
            "allowanceBits": struct.pack(">d", allowance).hex(),
            "comparison": row["expectedFullCommand"],
        }
        errors = compare(actual, expected)
        records.append({"id": row["id"], "errors": errors})
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        if errors:
            raise ValueError("FIRST exact boundary mismatch: " + row["id"])
    result = {
        "format": "oba-apar-axon-private-exact-command-boundary-v1",
        "records": records,
        "scope": "Five original exact binary64 operand identities/full-command expectations, overlapping original scalar coverage; zero full-rule admission credit.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_csv_records(repository: Path, output: Path) -> dict:
    output.mkdir()
    rows = json.loads(
        (
            repository / "docs/evidence/apar-r-native-20261216/csv-record-guard-controls.json"
        ).read_text()
    )["controls"]
    records = []
    for row in rows:
        target = output / row["id"]
        target.mkdir()
        path = target / "original.csv"
        path.write_bytes(row["csvText"].encode("utf-8"))
        errors = []
        try:
            actual = csv_input(path)
        except APARError as error:
            actual = error.envelope()
            if row.get("expectedCode") != error.code or row.get("expectedPath") != error.path:
                errors.append("Unexpected CSV transport refusal")
        else:
            if "expectedCode" in row:
                errors.append("Expected original CSV refusal")
            else:
                errors.extend(compare(len(actual["timestamps"]), row["expectedRows"], "/rows"))
                errors.extend(compare(actual["columns"]["h"], row["expectedH"], "/h"))
                if "expectedClockCode" in row:
                    expression = "obaAparExactClocks(ticks,true)"
                    try:
                        execute(
                            repository,
                            output,
                            "clock-" + row["id"],
                            emit(expression, "ticks: " + literal(actual["timestamps"])),
                        )
                    except APARError as error:
                        if (
                            error.code != row["expectedClockCode"]
                            or error.path != row["expectedClockPath"]
                        ):
                            errors.append("Unexpected original blank UTC refusal")
                    else:
                        errors.append("Original invalid UTC was accepted")
        (target / "actual-transport.json").write_text(json.dumps(actual, indent=2) + "\n")
        records.append({"id": row["id"], "errors": errors})
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        if errors:
            raise ValueError("FIRST original CSV-record mismatch: " + row["id"])
    result = {
        "format": "oba-apar-axon-private-original-CSV-records-v1",
        "records": records,
        "scope": "Original8 CSV transport distinctions and declared empty-clock refusal; no scientific arrays/full-case credit.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_clock_domains(repository: Path, output: Path) -> dict:
    output.mkdir()
    rows = json.loads(
        (
            repository / "docs/evidence/apar-r-native-20261216/clock-domain-guard-controls.json"
        ).read_text()
    )["controls"]
    codecs = {
        "raw-then-utc-exact-minute": "numeric",
        "utc-then-raw-exact-minute": "utc",
        "invalid-first-before-domain-change": "numeric",
        "homogeneous-raw": "numeric",
        "homogeneous-utc": "utc",
    }
    records = []
    for row in rows:
        clock = (
            "obaAparNumericClocks(ticks)"
            if codecs[row["id"]] == "numeric"
            else "obaAparExactClocks(ticks,true)"
        )
        expression = (
            "do times: " + clock + "; return {accepted:true,link:times[1]-times[0]==60} end"
        )
        try:
            actual = execute(
                repository,
                output,
                row["id"],
                emit(expression, "ticks: " + literal(row["timestamps"])),
            )
        except APARError as error:
            actual = error.envelope()
            errors = (
                []
                if error.code == row.get("expectedCode") and error.path == row.get("expectedPath")
                else ["clock error code/path"]
            )
        else:
            errors = compare(
                actual,
                {
                    "accepted": row.get("expectedAccepted"),
                    "link": row.get("expectedAdmitted60SecondLink"),
                },
            )
        (output / row["id"] / "actual.json").write_text(json.dumps(actual) + "\n")
        records.append({"id": row["id"], "codec": codecs[row["id"]], "errors": errors})
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        if errors:
            raise ValueError("FIRST original clock-domain mismatch: " + row["id"])
    result = {
        "format": "oba-apar-axon-private-original-clock-domains-v1",
        "records": records,
        "scope": "Five original mixed/homogeneous-domain witnesses via EXPLICIT declared numeric/UTC codecs, not a new autodetect domain or year0000 claim.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
