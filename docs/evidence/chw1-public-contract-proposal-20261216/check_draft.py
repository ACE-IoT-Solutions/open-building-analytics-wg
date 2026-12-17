"""Structural-only draft checks; never evaluate a FDD rule or unit conversion."""

from copy import deepcopy
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

HERE = Path(__file__).resolve().parent


def main():
    schemas = {
        path.name: json.loads(path.read_bytes()) for path in (HERE / "schema-draft").glob("*.json")
    }
    registry = Registry().with_resources(
        (name, Resource.from_contents(schema)) for name, schema in schemas.items()
    )
    for schema in schemas.values():
        Draft202012Validator.check_schema(schema)
    request = Draft202012Validator(schemas["request.schema.json"], registry=registry)
    response = Draft202012Validator(schemas["response.schema.json"], registry=registry)
    diagnostic = Draft202012Validator(schemas["diagnostic.schema.json"], registry=registry)
    index = json.loads((HERE / "_generated/projected-source-index.json").read_bytes())
    assert len(index["records"]) == 66
    for record in index["records"]:
        folder = HERE / "_generated/projected-source-corpus" / record["caseId"]
        request.validate(json.loads((folder / "request.json").read_bytes()))
        expected = json.loads((folder / "expected.json").read_bytes())
        (diagnostic if "error" in expected else response).validate(expected)
    base = json.loads(
        (HERE / "_generated/public-controls/source-bound-fault/request.bin").read_bytes()
    )
    request.validate(base)
    invalid = deepcopy(base)
    invalid["binding"]["roles"]["chiller_electric_power"]["unit"] = "W"
    assert not request.is_valid(invalid), "Units context must constrain binding units"
    invalid = deepcopy(base)
    invalid["bindings"] = []
    assert not request.is_valid(invalid), "Reject cross-adapter field"
    invalid = deepcopy(base)
    invalid["columns"]["supply_chilled_water_temperature"][0] = True
    assert not request.is_valid(invalid), "Boolean cell is not numeric"
    empty = {"profileId": base["profileId"], "groups": []}
    response.validate(empty)
    invalid = deepcopy(empty)
    invalid["raw"] = []
    assert not response.is_valid(invalid), "Aggregate transport cannot invent raw state"
    error = {
        "profileId": base["profileId"],
        "ruleId": base["ruleId"],
        "error": {"code": "profile_unavailable", "path": "", "message": "Unavailable"},
    }
    diagnostic.validate(error)
    error["error"]["sqlState"] = "22003"
    assert not diagnostic.is_valid(error), "Unavailable is not source SQLSTATE"
    error["error"]["code"] = "source_execution_error"
    diagnostic.validate(error)
    del error["error"]["sqlState"]
    assert not diagnostic.is_valid(error), "Source execution requires declared SQLSTATE"
    print(
        json.dumps(
            {
                "scope": "Draft schema structure only; no native/converted output evaluated",
                "schemas": len(schemas),
                "projectedSourceRequestsAndExpected": 66,
                "negativeControls": 6,
                "allPass": True,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
