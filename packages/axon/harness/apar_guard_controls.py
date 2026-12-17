"""Original static APAR configuration/identifier guards; native admission only."""

import json
from pathlib import Path

from packages.axon.harness.apar_api import APARError
from packages.axon.harness.apar_controls import emit, execute
from packages.axon.harness.source_transport import literal


def binding(supplied: bool = False) -> dict:
    proof = {
        "classifierId": "oba-apar-context-v1",
        "policyId": "oba-apar-table-v1",
        "tolerances": {"heating": 0.02, "cooling": 0.02, "mixing": 0.02},
    }
    return {
        "classifierId": "oba-apar-context-v1",
        "equipmentId": "AHU-A",
        "topology": "single-duct-hydronic-ahu",
        "occupancyColumn": "occupied",
        "tolerances": proof["tolerances"],
        "commands": {},
        "mode": {"kind": "supplied", "column": "mode", "provenance": proof}
        if supplied
        else {
            "kind": "derived",
            "heatingColumn": "hc",
            "coolingColumn": "cc",
            "mixingColumn": "dmp",
            "minimumMixingCommand": {"column": "minimum"},
        },
    }


def guard_input(row: dict, supplied: bool = False) -> dict:
    base = binding(supplied)
    patch = row.get("bindingPatch", {})
    value = {**base, **patch}
    if "mode" in patch:
        value["mode"] = {**base["mode"], **patch["mode"]}
    if "equipmentId" in row:
        value["equipmentId"] = row["equipmentId"]
    times = row.get("timestamps", [0, 60])
    columns = {
        name: [number] * len(times)
        for name, number in {
            "occupied": 1,
            "mode": 2,
            "hc": 50,
            "cc": 0,
            "dmp": 20,
            "minimum": 20,
            "discharge_air_temperature": 20,
            "mixed_air_temperature": 20,
        }.items()
    }
    if "columnValues" in row:
        columns["equipment_id"] = row["columnValues"]
    return {
        "binding": value,
        "parameters": row.get("parameterPatch", {}),
        "input": {"timestamps": times, "columns": columns},
    }


def guard(repository: Path, output: Path, identity: str, request: dict) -> dict:
    expression = """do
      record: obaAparRecord("apar.r07")
      p: obaAparParameters(obaAparBaseline("apar.r07"),data["parameters"])
      b: obaAparBinding(record,p,data["binding"])
      obaAparFrame(data["input"],record,b,"numeric")
      return {accepted:true}
    end"""
    try:
        return execute(repository, output, identity, emit(expression, "data: " + literal(request)))
    except APARError as error:
        return {"accepted": False, "code": error.code, "path": error.path}


def run_guards(repository: Path, output: Path) -> dict:
    output.mkdir()
    base = repository / "docs/evidence/apar-intake"
    records = []

    def retain(identity: str, actual: dict, code=None, path=None):
        errors = []
        if code is None:
            if actual != {"accepted": True}:
                errors.append("expected exact admission success")
        elif actual.get("code") != code or (path is not None and actual.get("path") != path):
            errors.append("expected original error code/path")
        (output / identity / "observed.json").write_text(json.dumps(actual) + "\n")
        records.append({"id": identity, "errors": errors})
        (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        if errors:
            raise ValueError("FIRST native admission mismatch: " + identity + str(actual))

    packet = json.loads((base / "configuration-controls.json").read_text())
    for row in packet["cases"]:
        actual = guard(repository, output, row["id"], guard_input(row))
        retain(row["id"], actual, row["expectedCode"], row["expectedPath"])
    packet = json.loads((base / "review-supplement/binding-controls.json").read_text())
    for row in packet["cases"]:
        if "rule" in row:
            continue  # Original point raw/reason belongs to a separate predicate lane.
        request = guard_input({}, supplied=True)
        if "equipment_id" in row:
            request["input"]["columns"]["equipment_id"] = row["equipment_id"]
        proof = request["binding"]["mode"]["provenance"]
        if "suppliedClassifierPolicyId" in row:
            proof["policyId"] = row["suppliedClassifierPolicyId"]
        if "suppliedClassifierTolerances" in row:
            proof["tolerances"] = row["suppliedClassifierTolerances"]
        retain(
            row["id"], guard(repository, output, row["id"], request), row["expected"].get("error")
        )
    packet = json.loads((base / "identifier-clarification/controls.json").read_text())
    for row in packet["cases"]:
        request = guard_input(row, supplied=True)
        if "suppliedProvenance" in row:
            request["binding"]["mode"]["provenance"].update(row["suppliedProvenance"])
        retain(row["id"], guard(repository, output, row["id"], request), row.get("expectedError"))
    result = {
        "format": "oba-apar-axon-private-original-admission-controls-v1",
        "records": records,
        "scope": "13 original configuration +5 static binding +4 identifier controls; no science/public/physical availability credit. Missing mixing-command point remains separate.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_pointer_controls(repository: Path, output: Path) -> dict:
    """Original pre-fix hand expectations, never historical wrong observed paths."""
    output.mkdir()
    expected = json.loads(
        (
            repository
            / "docs/evidence/apar-native-admission/python-pointer-overlay/pre-fix-hand-probe.json"
        ).read_text()
    )["expectedBeforeEvaluation"]
    records = []
    for identity, patch in [
        ("unknownParameter", {"parameterPatch": {"a/b~c": 0}}),
        ("unknownBindingField", {"bindingPatch": {"a/b~c": 0}}),
    ]:
        actual = guard(repository, output, identity, guard_input(patch))
        owned = {key: actual.get(key) for key in ("code", "path")}
        if owned != expected[identity]:
            raise ValueError("FIRST original JSONPointer mismatch: " + identity + str(actual))
        (output / identity / "observed.json").write_text(json.dumps(actual) + "\n")
        records.append({"id": identity, "observed": owned})
    result = {
        "format": "oba-apar-axon-private-original-pointer-v1",
        "records": records,
        "scope": "Original two expectedBeforeEvaluation code/path objects only, not the historical wrong actual paths or six unretained external controls.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
