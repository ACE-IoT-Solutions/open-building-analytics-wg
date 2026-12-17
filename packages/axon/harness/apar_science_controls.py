"""Original independent arithmetic/normalization/Boolean control transport only."""

import json
from pathlib import Path

from packages.axon.harness.apar_conformance import compare
from packages.axon.harness.apar_controls import emit, execute
from packages.axon.harness.apar_temporal_controls import evaluate, fixture
from packages.axon.harness.source_transport import literal

COLUMNS = {
    "supply": "discharge_air_temperature",
    "mixed": "mixed_air_temperature",
    "return": "return_air_temperature",
    "outdoor": "outdoor_air_intake_temperature",
    "supplyAirTemperature": "discharge_air_temperature",
    "supplyAirTemperatureSetpoint": "discharge_air_temperature_setpoint",
    "heatingCommandPercent": "hc",
    "coolingCommandPercent": "cc",
    "mixingCommandPercent": "dmp",
    "minimumMixingCommandPercent": "minimum",
}
DIAGNOSTICS = {
    "supplyMean": "averagedSupplyAirTemperature",
    "mixedMean": "averagedMixedAirTemperature",
    "expectedSupplyMean": "averagedSupplyAirTemperature",
    "expectedMixedMean": "averagedMixedAirTemperature",
    "normalizedHeating": "normalizedHeatingCommand",
    "normalizedCooling": "normalizedCoolingCommand",
    "normalizedMixing": "normalizedMixingCommand",
    "mixingMean": "averagedMixingCommand",
    "coolingMean": "averagedCoolingCommand",
    "inputEligibility": "inputEligibility",
    "unrepresentableArithmetic": "unrepresentableArithmetic",
    "trueElapsedSeconds": "trueElapsedSeconds",
}
ALIASES = {"damperAllowance": "damperTolerance", "coolingAllowance": "coolingTolerance"}


def science_fixture(row: dict, number: int) -> dict:
    request = fixture(row, {}, number=number)
    for key, value in row.get("parameters", {}).items():
        key = ALIASES.get(key, key)
        if key not in request["parameters"]:
            raise ValueError("Unknown hand parameter mapping: " + key)
        request["parameters"][key] = value
    for key, name in COLUMNS.items():
        if key in row:
            request["frame"]["columns"][name] = row[key]
    request["binding"]["commands"] = {
        "heatingColumn": "hc",
        "coolingColumn": "cc",
        "mixingColumn": "dmp",
        "minimumMixingCommand": {"column": "minimum"},
    }
    return request


def expected_fields(row: dict) -> dict:
    if "expected" in row:
        return row["expected"]
    names = {"raw", "confirmed", "summary", "arithmeticDiagnostic", *DIAGNOSTICS}
    return {key: value for key, value in row.items() if key in names}


def check(actual: dict, expected: dict) -> list[str]:
    errors = []
    for key, value in expected.items():
        if key in ("raw", "confirmed", "summary"):
            observed = actual[key]
        elif key == "inputEligibility":
            observed = [
                None if flag is None else flag == 1
                for flag in actual["diagnostics"]["inputEligibility"]
            ]
        elif key == "arithmeticDiagnostic":
            observed = [
                "unrepresentable_arithmetic" if flag == 1 else None
                for flag in actual["diagnostics"]["unrepresentableArithmetic"]
            ]
        else:
            observed = actual["diagnostics"][DIAGNOSTICS[key]]
        errors.extend(compare(observed, value, "/" + key))
    return errors


def run_science_controls(repository: Path, output: Path) -> dict:
    output.mkdir()
    base = repository / "docs/evidence/apar-intake"
    records = []

    def retain(identity: str, actual: dict, errors: list):
        (output / identity / "actual-full.json").write_text(json.dumps(actual) + "\n")
        records.append({"id": identity, "errors": errors})
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        if errors:
            raise ValueError("FIRST science-control mismatch: " + identity + str(errors[:3]))

    packet = json.loads((base / "arithmetic-eligibility-oracles.json").read_text())
    for row in packet["cases"]:
        if "processedOperands" in row:
            data = {"values": row["processedOperands"], "parameters": row["parameters"]}
            expression = """do
              v: data["values"]; p: data["parameters"]
              ratio: obaAparDiv(obaAparSub(v["M"],v["R"]),obaAparSub(v["O"],v["R"]))
              eligibility: obaAparFractionEligibility(v,p)
              return {estimatedFraction:ratio,inputEligibility:eligibility["eligible"] == 1,expectedComparison:obaAparFractionComparison(v,p)}
            end"""
            actual = execute(
                repository, output, row["id"], emit(expression, "data: " + literal(data))
            )
            expected = {
                key: row[key]
                for key in ("estimatedFraction", "inputEligibility", "expectedComparison")
            }
            retain(row["id"], actual, compare(actual, expected))
        else:
            actual = evaluate(repository, output, row["id"], science_fixture(row, row["rule"]))
            retain(row["id"], actual, check(actual, expected_fields(row)))
    packet = json.loads((base / "review-supplement/temporal-oracles.json").read_text())
    for row in packet["cases"]:
        actual = evaluate(repository, output, row["id"], science_fixture(row, row["rule"]))
        retain(row["id"], actual, check(actual, expected_fields(row)))
    supplement = json.loads(
        (
            repository
            / "docs/evidence/apar-axon-private-source-20261216/literal-two-bank-supplement.json"
        ).read_text()
    )
    for row in supplement["cases"]:
        actual = evaluate(repository, output, row["id"], science_fixture(row, row["rule"]))
        retain(row["id"], actual, check(actual, row["expected"]))
    packet = json.loads(
        (
            repository / "docs/evidence/apar-rust-candidate/boolean-controls/controls.json"
        ).read_text()
    )
    for row in packet["controls"]:
        original = row["input"]
        data = {
            "times": original["timestamps"],
            "occupied": original["occupied"],
            "mode": original["suppliedMode"],
            "parameters": row["parameters"],
            **{key: value for key, value in original.items() if key in COLUMNS},
        }
        actual = evaluate(
            repository, output, row["id"], science_fixture(data, int(row["ruleId"][-2:]))
        )
        retain(row["id"], actual, check(actual, row["expected"]))
    result = {
        "format": "oba-apar-axon-private-original-science-controls-v1",
        "records": records,
        "scope": "Original fixed hand arrays and native arithmetic only; not public card/physical/351 credit.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
