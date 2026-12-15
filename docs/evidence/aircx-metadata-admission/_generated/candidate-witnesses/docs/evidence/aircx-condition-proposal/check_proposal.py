"""Check NONLIVE metadata/schema shape only; no condition or numeric oracle evaluation."""

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent
BASE = "https://oba.example/nonlive-aircx/"
SCHEMAS = {p.name: json.loads(p.read_text()) for p in (ROOT / "schemas").glob("*.json")}
REGISTRY = Registry().with_resources(
    (BASE + name, Resource.from_contents(value)) for name, value in SCHEMAS.items()
)
CHECKS = []


def record(name, passed):
    assert passed, name
    CHECKS.append(name)


def valid(name, value):
    schema = {"$ref": BASE + name}
    return Draft202012Validator(schema, registry=REGISTRY).is_valid(value)


def valid_parameters(value):
    if not valid("parameters.schema.json", value):
        return False
    try:
        return all(
            type(number) in (int, float) and math.isfinite(number)
            for number in value["parameters"].values()
        )
    except OverflowError:
        return False


def cohort(name, unit):
    return {
        "cohortId": name,
        "unit": unit,
        "members": [
            {
                "memberId": name + ".1",
                "equipmentId": "AHU-A",
                "column": name,
                "provenance": "Shape-only authored binding, no installation claim",
            }
        ],
        "scopeProvenance": "Shape-only explicit cohort",
    }


def binding(condition):
    group = condition["groupId"]
    result = {
        "profileId": condition["profileId"],
        "conditionId": condition["conditionId"],
        "groupId": group,
        "equipmentId": "AHU-A",
        "identityColumn": "equipment_id",
        "reportingTimezone": "America/New_York",
        "intendedSamplePeriodSeconds": 60,
        "scopeProvenance": "Shape-only full-parent fixture",
        "proof": {"kind": "status-any", "cohort": cohort("proof", "1")},
    }
    if group == "airside":
        result["cohorts"] = {
            "supplyTemperature": cohort("supply", "°C"),
            "ductPressure": cohort("pressure", "Pa"),
            "zoneDampers": cohort("dampers", "%"),
            "zoneReheat": cohort("reheat", "%"),
        }
        result["optionalTargets"] = {
            "supplyTemperatureTarget": {"kind": "absent", "reason": "Not commissioned"},
            "ductPressureTarget": {"kind": "absent", "reason": "Not commissioned"},
        }
        if condition["conditionId"] == "aircx.air.unoccupied-fan-operation":
            result["schedule"] = {
                "weekly": {str(n): [] for n in range(1, 8)},
                "dateExceptions": {},
            }
    elif group == "economizer":
        result["cohorts"] = {
            "outdoorTemperature": cohort("outdoor", "°C"),
            "returnTemperature": cohort("return", "°C"),
            "mixedTemperature": cohort("mixed", "°C"),
            "coolingCommand": cohort("cooling", "%"),
            "outdoorDamperCommand": cohort("damper", "%"),
        }
        result["economizerMethod"] = "differential-dry-bulb"
    else:
        result["cohorts"] = {
            "loopPressure": cohort("pressure", "Pa"),
            "supplyWaterTemperature": cohort("supply", "°C"),
            "returnWaterTemperature": cohort("return", "°C"),
            "pumpCommands": cohort("pumps", "%"),
        }
        if condition["conditionId"] == "aircx.hw.high-loop-pressure":
            result["cohorts"]["outdoorTemperature"] = cohort("outdoor", "°C")
        result["optionalTargets"] = {
            "loopPressureTarget": {"kind": "absent", "reason": "Not commissioned"},
            "supplyWaterTemperatureTarget": {
                "kind": "absent",
                "reason": "Not commissioned",
            },
        }
    return result


def main():
    refs = json.loads((ROOT / "source-references.json").read_text())
    for item in refs["references"]:
        record(
            "frozen pin " + item["sha256"],
            hashlib.sha256(Path(item["path"]).read_bytes()).hexdigest()
            == item["sha256"],
        )
    operational = Path(refs["references"][2]["path"])
    master = json.loads(operational.read_text())
    source_root = operational.parents[3]
    for part in master["parts"]:
        part_path = source_root / part["path"]
        record(
            "operational part " + part["path"],
            hashlib.sha256(part_path.read_bytes()).hexdigest() == part["sha256"],
        )
        for item in json.loads(part_path.read_text())["files"]:
            record(
                "immutable operational leaf " + item["path"],
                hashlib.sha256((source_root / item["path"]).read_bytes()).hexdigest()
                == item["sha256"],
            )
    inventory = json.loads((operational.parent / "hand/inventory.json").read_text())
    record("original121 abstract controls", inventory["totalControls"] == 121)
    for name, schema in SCHEMAS.items():
        Draft202012Validator.check_schema(schema)
        CHECKS.append("schema meta-valid " + name)
    index = json.loads((ROOT / "condition-index.json").read_text())["conditions"]
    record(
        "exact17 unique conditions",
        len(index) == len({v["conditionId"] for v in index}) == 17,
    )
    parameters = json.loads((ROOT / "parameter-contract.json").read_text())
    definitions = {}
    for name in parameters["definitionParts"]:
        part = json.loads((ROOT / name).read_text())
        record(
            "parameter part keys distinct " + name, not definitions.keys() & part.keys()
        )
        definitions.update(part)
    record("55 adjustable controls", len(definitions) == 55)
    record(
        "three fixed timers",
        all(
            parameters["fixedPolicy"][name] == value
            for name, value in (
                ("maximumObservedGapSeconds", 300),
                ("airStartupSeconds", 900),
                ("sensorQualificationFreshnessSeconds", 3600),
            )
        ),
    )
    record(
        "daily reason precedence",
        parameters["fixedPolicy"]["dailyPrimaryReasonOrder"]
        == [
            "data_gap",
            "incomplete_day",
            "missing_evidence",
            "no_eligible_data",
            "insufficient_count",
        ],
    )
    for entry in index:
        condition = json.loads((ROOT / entry["path"]).read_text())
        current = binding(condition)
        record(
            "full parent binding " + condition["conditionId"],
            valid("binding.schema.json", current),
        )
        record(
            "empty overrides " + condition["conditionId"],
            valid(
                "parameters.schema.json",
                {"conditionId": condition["conditionId"], "parameters": {}},
            ),
        )
        example = {
            "id": "shape-only",
            "conditionId": condition["conditionId"],
            "kind": "missing",
            "title": "Schema shape only; no condition oracle",
            "binding": current,
            "parameters": {},
            "input": {"columns": [], "rows": []},
            "basis": {
                "kind": "hand-derived",
                "derivation": "Structural shape only",
                "canonicalWireWitnessIds": [],
                "sourceLocators": ["shape only"],
            },
            "expectedPath": "not-an-authored-condition-case.json",
        }
        record(
            "case structural branch " + condition["conditionId"],
            valid("case.schema.json", example),
        )
        other = next(
            item for item in index if item["conditionId"] != condition["conditionId"]
        )
        example["binding"] = binding(json.loads((ROOT / other["path"]).read_text()))
        record(
            "case binding identity mismatch " + condition["conditionId"],
            not valid("case.schema.json", example),
        )
        empty_shape = {
            "profileId": condition["profileId"],
            "conditionId": condition["conditionId"],
            "groupId": condition["groupId"],
            "equipmentId": "AHU-A",
            "inputCount": 0,
            "completedRecords": [],
            "observationEligibility": [],
            "pendingState": [],
            "abortedBanks": [],
            "parameterEvidence": {},
        }
        record(
            "output structural branch " + condition["conditionId"],
            valid("output.schema.json", empty_shape),
        )
        empty_shape["raw"] = []
        record(
            "no synthetic raw adapter " + condition["conditionId"],
            not valid("output.schema.json", empty_shape),
        )
        for name in condition["parameterNames"]:
            record(
                "defined parameter " + condition["conditionId"] + "/" + name,
                name in definitions,
            )
        for fixed in parameters["excludedOverrideNames"]:
            record(
                "fixed override rejected " + condition["conditionId"] + "/" + fixed,
                not valid(
                    "parameters.schema.json",
                    {"conditionId": condition["conditionId"], "parameters": {fixed: 1}},
                ),
            )
        for field in current:
            missing = deepcopy(current)
            del missing[field]
            if field != "schedule":
                record(
                    "required binding field " + condition["conditionId"] + "/" + field,
                    not valid("binding.schema.json", missing),
                )
        extra = {**current, "invented": True}
        record(
            "unknown binding field " + condition["conditionId"],
            not valid("binding.schema.json", extra),
        )
        for name in current["cohorts"]:
            missing = deepcopy(current)
            del missing["cohorts"][name]
            record(
                "required full-parent cohort " + condition["conditionId"] + "/" + name,
                not valid("binding.schema.json", missing),
            )
    hw = binding(
        json.loads((ROOT / "conditions/aircx.hw.high-loop-pressure.json").read_text())
    )
    del hw["cohorts"]["outdoorTemperature"]
    record("HW DP leaf OAT required", not valid("binding.schema.json", hw))
    hw["conditionId"] = "aircx.hw.high-supply-water-temperature"
    record("HW other leaf OAT not global", valid("binding.schema.json", hw))
    hw["proof"] = {"kind": "mean-speed", "cohort": cohort("speed", "%")}
    record("HW no speed fallback", not valid("binding.schema.json", hw))
    for condition in index:
        for value in (True, "10", float("inf"), float("nan")):
            record(
                "typed override rejected " + condition["conditionId"] + repr(value),
                not valid_parameters(
                    {
                        "conditionId": condition["conditionId"],
                        "parameters": {"minimumSamples": value},
                    }
                ),
            )
    for name, definition in definitions.items():
        owner = next(
            entry["conditionId"]
            for entry in index
            if name in json.loads((ROOT / entry["path"]).read_text())["parameterNames"]
            or any(
                name in names
                for names in json.loads((ROOT / entry["path"]).read_text())
                .get("bindingConditionalParameters", {})
                .values()
            )
        )
        for bad in (True, "10", float("nan"), float("inf"), 10**400):
            record(
                "finite typed control " + name + repr(bad),
                not valid_parameters({"conditionId": owner, "parameters": {name: bad}}),
            )
        bounds = definition["schemaBounds"]
        if bounds.get("minimum") == 0 or bounds.get("exclusiveMinimum") == 0:
            record(
                "negative control bound " + name,
                not valid_parameters({"conditionId": owner, "parameters": {name: -1}}),
            )
        if bounds.get("maximum") == 100:
            record(
                "percent upper bound " + name,
                not valid_parameters({"conditionId": owner, "parameters": {name: 101}}),
            )
        if bounds["type"] == "integer":
            record(
                "integral count bound " + name,
                not valid_parameters({"conditionId": owner, "parameters": {name: 1.5}}),
            )
    for timestamp in ("2026-01-01T00:00:00Z", "2026-01-01T00:00:00.123456000Z"):
        data = {"columns": [], "rows": [{"timestampUtc": timestamp, "values": {}}]}
        record("UTC lexical admission " + timestamp, valid("input.schema.json", data))
    for timestamp in (
        "2026-01-01T00:00:00.1234561Z",
        "2026-01-01T00:00:00.١Z",
        "2026-01-01T00:00:00+01:00",
        "2026-01-01T00:00:00Z\n",
    ):
        record(
            "UTC lexical rejection " + repr(timestamp),
            not valid(
                "input.schema.json",
                {"columns": [], "rows": [{"timestampUtc": timestamp, "values": {}}]},
            ),
        )
    for tick in ("0", "-1", "1767225600000000"):
        record(
            "integer microtick admission " + tick,
            valid(
                "input.schema.json",
                {"columns": [], "rows": [{"epochMicroseconds": tick, "values": {}}]},
            ),
        )
    for tick in ("-0", "01", "1.0", 1000, "١", "1\n"):
        record(
            "integer microtick rejection " + repr(tick),
            not valid(
                "input.schema.json",
                {"columns": [], "rows": [{"epochMicroseconds": tick, "values": {}}]},
            ),
        )
    record("empty table shape", valid("input.schema.json", {"columns": [], "rows": []}))
    record(
        "duplicate table column rejected",
        not valid("input.schema.json", {"columns": ["a", "a"], "rows": []}),
    )
    record(
        "valid timezone example", ZoneInfo("America/New_York").key == "America/New_York"
    )
    for value in definitions.values():
        record(
            "source-qualified control " + value["scope"],
            bool(value["sourceLocators"])
            and all(
                key in value
                for key in (
                    "sourceDefault",
                    "sourceUnit",
                    "canonicalUnit",
                    "schemaBounds",
                )
            ),
        )
    print(
        json.dumps(
            {
                "scope": "NONLIVE structural checks only; no numerical oracle/kernel",
                "checksPassed": len(CHECKS),
                "conditions": 17,
                "adjustableControls": 55,
                "sourceReferences": 4,
                "fullConditionCases": 0,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
