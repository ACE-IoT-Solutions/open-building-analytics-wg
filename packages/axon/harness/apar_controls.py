"""Original fixed hand/control transport; all candidate calculations remain native Axon."""

import json
from pathlib import Path
import uuid

from packages.axon.harness.apar_api import APARError, parse_native, verify_card_witness
from packages.axon.harness.apar_conformance import compare
from packages.axon.harness.apar_metadata import authority
from packages.axon.harness.run import ARTIFACTS, execute_script
from packages.axon.harness.source_transport import literal


def execute(repository: Path, output: Path, identity: str, script: str):
    verify_card_witness(repository)
    target = output / identity
    target.mkdir()
    (target / "request.axon").write_text(script)
    label = "apar-control-" + identity + "-" + uuid.uuid4().hex
    (target / "invocation.json").write_text(json.dumps({"label": label}) + "\n")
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
                (target / (suffix + ".txt")).write_bytes(saved.read_bytes())
    (target / "stdout.txt").write_text(stdout)
    return parse_native(stdout)


def emit(expression: str, inputs: str) -> str:
    return (
        inputs
        + "\ncontrolWitness: () => "
        + expression
        + "\nresult: controlWitness()"
        + '\necho("OBA_BEGIN"); echo(obaAparJson(result)); echo("OBA_END")\n'
    )


def scalar_cases(repository: Path) -> list[dict]:
    base = repository / "docs/evidence/apar-intake"
    original = json.loads((base / "raw-comparison-oracles.json").read_text())
    groups = [
        original,
        json.loads((base / "card-authoring-supplement.json").read_text()),
        json.loads(
            (repository / "docs/evidence/apar-s5-supplement/new-scalar-oracles.json").read_text()
        ),
    ]
    registry = authority()["registry"]["rules"]
    result = []
    for group in groups:
        for row in group["cases"]:
            record = next(item for item in registry if item["ruleNumber"] == row["rule"])
            parameters = {
                key: value["default"] for key, value in record["parameterDefinitions"].items()
            }
            source = {
                **original["parameters"],
                **group.get("parameters", {}),
                **row["processedOperands"],
            }
            for symbol, definition in record["operands"].items():
                if definition["stage"] == "parameter" and symbol in source:
                    parameters[definition["parameter"]] = source[symbol]
            values = {
                key: source[key]
                for key in ("S", "SP", "M", "R", "O", "co", "h", "c", "d")
                if key in source
            }
            result.append(
                {
                    "id": row["id"],
                    "number": row["rule"],
                    "values": values,
                    "parameters": parameters,
                    "count": source.get("modeTransitionCount", 0),
                    "expected": row["expectedComparison"],
                }
            )
    return result


def run_initial_controls(repository: Path, output: Path) -> dict:
    """First fixed representation/scalar/context lane; no temporal/full-API credit."""
    output.mkdir()
    records = []
    numbers = json.loads(
        (
            repository
            / "docs/evidence/apar-axon-private-source-20261216/number-primitive-controls.json"
        ).read_text()
    )["cases"]
    # Raw input literal hex AND the native JSON body are both retained for independent decoding.
    for row in numbers:
        script = emit(
            "({bits:obaSourceFloatHex(number),value:number})", "number: " + row["decimalLiteral"]
        )
        value = execute(repository, output, "number-" + row["id"], script)
        if value["bits"] != row["binary64Hex"]:
            raise ValueError("FIRST representation mismatch: " + row["id"])
        import struct

        if struct.pack(">d", float(value["value"])).hex() != row["binary64Hex"]:
            raise ValueError("FIRST numeric JSON roundtrip mismatch: " + row["id"])
        records.append({"group": "representation", "id": row["id"], "pass": True})
    for row in scalar_cases(repository):
        inputs = "data: " + literal({key: value for key, value in row.items() if key != "expected"})
        actual = execute(
            repository,
            output,
            "scalar-" + row["id"],
            emit(
                'obaAparPredicate(data["number"],data["values"],data["parameters"],data["count"])',
                inputs,
            ),
        )
        errors = compare(actual, row["expected"])
        if errors:
            raise ValueError("FIRST hand scalar mismatch: " + row["id"])
        records.append({"group": "handScalar", "id": row["id"], "pass": True})
    contexts = json.loads(
        (repository / "docs/evidence/apar-intake/context-oracles.json").read_text()
    )
    tolerances = {
        "heating": contexts["tolerances"]["heating"],
        "cooling": contexts["tolerances"]["cooling"],
        "mixing": contexts["tolerances"]["damper"],
    }
    for row in contexts["cases"]:
        inputs = "data: " + literal(row["input"]) + "\ntolerances: " + literal(tolerances)
        expression = 'obaAparContext(data["occupied"],data["hc"],data["cc"],data["dmp"],data["minimum"],tolerances,false,null)'
        actual = execute(repository, output, "context-" + row["id"], emit(expression, inputs))
        if compare(actual, row["expected"]):
            raise ValueError("FIRST hand context mismatch: " + row["id"])
        records.append({"group": "handContext", "id": row["id"], "pass": True})
    supplied = json.loads(
        (repository / "docs/evidence/apar-intake/supplied-mode-oracles.json").read_text()
    )
    for row in supplied["cases"]:
        inputs = "data: " + literal(row["input"]) + "\ntolerances: " + literal(tolerances)
        expression = (
            'obaAparContext(data["occupied"],null,null,null,null,tolerances,true,data["mode"])'
        )
        actual = execute(repository, output, "supplied-" + row["id"], emit(expression, inputs))
        if compare(actual, row["expected"]):
            raise ValueError("FIRST supplied-context mismatch: " + row["id"])
        records.append({"group": "suppliedContext", "id": row["id"], "pass": True})
    records.extend(run_clock_controls(repository, output))
    result = {
        "schemaVersion": "oba-apar-axon-private-controls-v1",
        "scope": "Representation/scalar/context/original-clock primitives only, not temporal/fullAPI/vector admission",
        "records": records,
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_clock_controls(repository: Path, output: Path) -> list[dict]:
    """Clock-only continuation; preserve the original143 successes without replay."""
    records = []
    clocks = json.loads(
        (repository / "docs/evidence/apar-rust-candidate/clock-controls/controls.json").read_text()
    )["controls"]
    for row in clocks:
        inputs = "ticks: " + literal(row["utcNanoseconds"])
        expression = "do times: obaAparExactClocks(ticks,false); return {accepted:true,projectedSeconds:times,admitted60SecondLink:times[1]-times[0]==60} end"
        try:
            actual = execute(repository, output, "clock-" + row["id"], emit(expression, inputs))
        except APARError as error:
            actual = {
                "accepted": False,
                "admitted60SecondLink": None,
                "code": error.code,
                "path": error.path,
            }
            (output / ("clock-" + row["id"]) / "error-envelope.json").write_text(
                json.dumps(error.envelope(), indent=2) + "\n"
            )
        if compare({key: actual.get(key) for key in row["expected"]}, row["expected"]):
            raise ValueError("FIRST original-nanosecond clock mismatch: " + row["id"])
        records.append(
            {
                "group": "originalClock9",
                "id": row["id"],
                "pass": True,
                "expectedScope": "Acceptance/link and declared code/path/projected fields only",
            }
        )
    return records
