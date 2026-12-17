"""Private physical positive/bad-card API guards; empty frames yield zero science credit."""

import json
from pathlib import Path

from packages.axon.harness.apar_api import (
    APARError,
    IDS,
    evaluate_apar,
    evaluate_apar_csv,
    invoke,
)
from packages.axon.harness.apar_availability_controls import Poison, PoisonPath
from packages.axon.harness.apar_conformance import compare
from packages.axon.harness.apar_guard_controls import binding
from packages.axon.harness.apar_metadata import authority

BASE = [
    "mode",
    "occupied",
    "occupancyElapsedSeconds",
    "modeElapsedSeconds",
    "knownContextElapsedSeconds",
    "trueElapsedSeconds",
    "inputEligibility",
    "normalizedHeatingCommand",
    "normalizedCoolingCommand",
    "normalizedMixingCommand",
    "unrepresentableArithmetic",
]
MEANS = {
    "S": "averagedSupplyAirTemperature",
    "SP": "averagedSupplyAirTemperatureSetpoint",
    "M": "averagedMixedAirTemperature",
    "R": "averagedReturnAirTemperature",
    "O": "averagedOutdoorAirTemperature",
    "h": "averagedHeatingCommand",
    "c": "averagedCoolingCommand",
    "d": "averagedMixingCommand",
}


def empty_case(identity: str) -> tuple[dict, dict, dict]:
    record = next(row for row in authority()["registry"]["rules"] if row["cardId"] == identity)
    owner = binding(supplied=True)
    owner["commands"] = {
        "heatingColumn": "hc",
        "coolingColumn": "cc",
        "mixingColumn": "dmp",
        "minimumMixingCommand": {"constant": 20},
    }
    columns = {key: [] for key in ("occupied", "mode", "hc", "cc", "dmp")}
    names = list(BASE)
    if record["ruleNumber"] == 28:
        names.append("transitionCount")
    for symbol, definition in record["operands"].items():
        if definition["stage"] in {"EWMA", "current-setting"}:
            columns[definition["role"]] = []
        if definition["stage"] in {"EWMA", "normalized-EWMA"}:
            names.append(MEANS[symbol])
    expected = {
        "raw": [],
        "confirmed": [],
        "diagnostics": {key: [] for key in names},
        "timeline": {"timestamps": [], "raw": [], "confirmed": []},
        "summary": {
            "status": "not_assessed",
            "reason": "no_data",
            "activeSeconds": 0,
            "coveredSeconds": 0,
            "faultSeconds": 0,
        },
    }
    return {"timestamps": [], "columns": columns}, owner, expected


def run_positive(repository: Path, output: Path) -> dict:
    output.mkdir()
    records = []
    for identity in IDS:
        data, owner, expected = empty_case(identity)
        actual = evaluate_apar(repository, identity, data, {}, apar_binding=owner)
        errors = compare(actual, expected)
        target = output / identity
        target.mkdir()
        (target / "actual-full.json").write_text(json.dumps(actual) + "\n")
        if errors:
            raise ValueError("FIRST empty public API mismatch: " + identity + str(errors))
        # Original identity-family confusion must refuse before constructing/opening CSV path.
        owner["classifierId"] = "oba-apar-table-v1"
        params_path, binding_path = target / "params.json", target / "binding.json"
        params_path.write_text("{}\n")
        binding_path.write_text(json.dumps(owner) + "\n")
        try:
            evaluate_apar_csv(repository, identity, PoisonPath(), params_path, binding_path)
        except APARError as error:
            if error.code != "invalid_configuration" or error.path != "/classifierId":
                raise
            (target / "config-before-file-error.json").write_text(
                json.dumps(error.envelope()) + "\n"
            )
        else:
            raise AssertionError("Bad classifier read a CSV or evaluated")
        records.append({"id": identity, "emptyFullEnvelope": True, "nativeConfigBeforeCSV": True})
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
    assert PoisonPath.touches == 0
    result = {
        "format": "oba-apar-axon-private-positive-API-guards-v1",
        "records": records,
        "pathTouches": PoisonPath.touches,
        "scope": "28 real private-positive physical declarations, empty five-field envelopes/config-before-file only; zero scientific/vector/global admission credit.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_bad_cards(repository: Path, output: Path) -> dict:
    output.mkdir()
    records = []
    for identity in IDS:
        calls = [
            (
                "typed-poison",
                lambda: evaluate_apar(
                    repository, identity, Poison(), Poison(), apar_binding=Poison(), streaming=True
                ),
            ),
            (
                "file-poison",
                lambda: evaluate_apar_csv(
                    repository, identity, PoisonPath(), PoisonPath(), PoisonPath(), streaming=True
                ),
            ),
            (
                "native-before-fields",
                lambda: invoke(repository, "obaAparEvaluate", {"ruleId": identity}),
            ),
        ]
        for lane, call in calls:
            try:
                call()
            except APARError as error:
                if error.code != "invalid_configuration" or error.path != "/card":
                    raise
                records.append({"id": identity, "lane": lane, "error": error.envelope()})
                (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
            else:
                raise AssertionError("Bad physical card accepted")
    assert Poison.touches == PoisonPath.touches == 0
    result = {
        "format": "oba-apar-axon-private-bad-card-guards-v1",
        "records": records,
        "payloadTouches": Poison.touches,
        "pathTouches": PoisonPath.touches,
        "scope": "28 actual private malformed-ID compiled physical cards;84 host/native refusals and zero science credit.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_available_batch_guards(repository: Path, output: Path) -> dict:
    """Prove batch refusal under actual availability, without touching operands."""
    output.mkdir()
    records = []
    for identity in IDS:
        for name, flag in [("true", True), ("numeric-zero", 0)]:
            try:
                evaluate_apar(
                    repository, identity, Poison(), Poison(), apar_binding=Poison(), streaming=flag
                )
            except APARError as error:
                if error.code != "unsupported_streaming" or error.path != "/streaming":
                    raise
                records.append({"id": identity, "lane": "typed-" + name, "error": error.envelope()})
            else:
                raise AssertionError("Available batch guard read/evaluated poison input")
    # The common native gate is exercised separately from the host facade.
    for name, flag in [
        ("true", True),
        ("numeric-zero", 0),
        ("null", None),
        ("text-false", "false"),
    ]:
        try:
            invoke(repository, "obaAparEvaluate", {"ruleId": IDS[0], "streaming": flag})
        except APARError as error:
            if error.code != "unsupported_streaming" or error.path != "/streaming":
                raise
            records.append({"id": IDS[0], "lane": "native-" + name, "error": error.envelope()})
        else:
            raise AssertionError("Native streaming gate admitted malformed request")
    assert Poison.touches == 0
    result = {
        "format": "oba-apar-axon-private-available-batch-guards-v1",
        "records": records,
        "payloadTouches": Poison.touches,
        "scope": "All28 available selectors host true/numeric0 +common native four kinds before required payload fields; zero scientific/vector credit.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
