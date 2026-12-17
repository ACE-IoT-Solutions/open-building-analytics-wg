"""Author the reviewed additive CHW branch; never generate an evaluator."""

from copy import deepcopy
import hashlib
import json
from typing import Any

PROFILE = "openfdd-chw-low-dt-postgres-16b34032-v1"
RULE = "openfdd.chw-1"
OUTPUT = "oba-openfdd-chw-low-dt-aggregate-v1"
LANGUAGES = ("python", "rust", "sql", "r", "axon", "cdl")
PATHS = {
    "python": "packages/python/src/open_building_analytics/chilled_water/__init__.py",
    "rust": "packages/rust/crates/oba-rules/src/chilled_water/mod.rs",
}
BEFORE = "85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778"


def canonical(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def pipeline_and_output(root):
    card = json.loads(
        (root / "docs/plans/chw1-spec06-migration-20261216/card-definition.json").read_bytes()
    )
    return card["pipeline"], card["outputs"]


def const_object(value):
    return {
        "type": "object",
        "properties": {key: {"const": item} for key, item in value.items()},
        "required": list(value),
        "additionalProperties": False,
    }


def pipeline_schema(pipeline):
    return {
        "type": "object",
        "properties": {"chilledWaterLowDelta": const_object(pipeline["chilledWaterLowDelta"])},
        "required": ["chilledWaterLowDelta"],
        "additionalProperties": False,
    }


def capability(language):
    common = {
        "schemaVersion": {"const": "oba-profile-capability-v2"},
        "profileId": {"const": PROFILE},
        "outputContractId": {"const": OUTPUT},
        "conformanceLevel": {"const": 1},
        "status": {"enum": ["not_implemented", "implemented"]},
        "path": {"type": ["string", "null"]},
        "authorityId": {"const": "oba-openfdd-chw-low-dt-hand-source-20261216"},
        "membershipManifest": {
            "type": "object",
            "properties": {
                "path": {"const": "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json"},
                "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
            },
            "required": ["path", "sha256"],
            "additionalProperties": False,
        },
    }
    absent = {"properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}}
    shape: dict[str, Any] = {
        "type": "object",
        "properties": common,
        "required": list(common),
        "additionalProperties": False,
    }
    if language in PATHS:
        shape["anyOf"] = [
            absent,
            {
                "properties": {
                    "status": {"const": "implemented"},
                    "path": {"const": PATHS[language]},
                }
            },
        ]
    else:
        shape["allOf"] = [absent]
    return shape


def migrate(before, root):
    if canonical(before) != BEFORE:
        raise ValueError("Unknown0.5schema preimage")
    pipeline, output = pipeline_and_output(root)
    result = deepcopy(before)
    pipe = pipeline_schema(pipeline)
    out = const_object(output)
    result["properties"]["pipeline"]["oneOf"].append(pipe)
    result["properties"]["outputs"]["oneOf"].append(out)
    implementations = {}
    for language in LANGUAGES:
        implementations[language] = {
            "properties": {
                "status": {"const": "not_implemented"},
                "path": {"type": "null"},
                "profiles": {
                    "type": "object",
                    "properties": {PROFILE: capability(language)},
                    "required": [PROFILE],
                    "additionalProperties": False,
                },
            },
            "required": ["profiles"],
        }
    required_roles = ["supply_chilled_water_temperature", "return_chilled_water_temperature"]
    optional_roles = [
        "chilled_water_screening_pump_command",
        "chilled_water_screening_pump_operating_status",
        "chilled_water_screening_chiller_operating_status",
        "chiller_electric_current",
        "chiller_electric_power",
        "chilled_water_volume_flow_rate",
        "chilled_water_screening_resolved_operating_status",
    ]
    unit = {
        "supply_chilled_water_temperature": "K",
        "return_chilled_water_temperature": "K",
        "chiller_electric_current": "A",
        "chiller_electric_power": "W",
        "chilled_water_volume_flow_rate": "m3/s",
    }

    def roles(names):
        return {
            "type": "array",
            "minItems": len(names),
            "maxItems": len(names),
            "prefixItems": [
                {"properties": {"name": {"const": name}, "unit": {"const": unit.get(name, "1")}}}
                for name in names
            ],
        }

    then = {
        "properties": {
            "id": {"const": RULE},
            "family": {"const": "openfdd"},
            "specVersion": {"const": "0.6.0"},
            "status": {"const": "draft"},
            "logic": {"properties": {"kind": {"const": "procedural"}}},
            "roles": {
                "properties": {"required": roles(required_roles), "optional": roles(optional_roles)}
            },
            "implementations": {"properties": implementations},
            "pipeline": pipe,
            "outputs": out,
            "math": {
                "properties": {
                    "symbols": {
                        "items": {
                            "not": {
                                "anyOf": [
                                    {"required": [name]}
                                    for name in [
                                        "stage",
                                        "sourceOperand",
                                        "aparOperand",
                                        "vpaccOperand",
                                        "unitaryOperand",
                                        "aircxOperand",
                                        "economizerOperand",
                                    ]
                                ]
                            }
                        }
                    }
                }
            },
        }
    }
    result["allOf"][0] = {
        "if": {"properties": {"pipeline": {"required": ["chilledWaterLowDelta"]}}},
        "then": then,
        "else": result["allOf"][0],
    }
    result["allOf"].append(
        {
            "if": {"properties": {"id": {"const": RULE}}},
            "then": {"properties": {"pipeline": pipe, "outputs": out}},
        }
    )
    presence = [
        {
            "properties": {
                "implementations": {
                    "properties": {
                        language: {
                            "required": ["profiles"],
                            "properties": {"profiles": {"required": [PROFILE]}},
                        }
                    }
                }
            }
        }
        for language in LANGUAGES
    ]
    result["allOf"].append(
        {
            "if": {"anyOf": presence},
            "then": {"properties": {"id": {"const": RULE}, "pipeline": pipe, "outputs": out}},
        }
    )
    return result
