"""Materialize structural proposal schemas only; never import/evaluate native rules."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = "openfdd-chw-low-dt-postgres-16b34032-v1"
RULE = "openfdd.chw-1"
ROLES = {
    "supply_chilled_water_temperature": ("supply_chilled_water_temperature", "DEG_C", "K"),
    "return_chilled_water_temperature": ("return_chilled_water_temperature", "DEG_C", "K"),
    "chilled_water_pump_command": ("chilled_water_pump_command", "1", "1"),
    "pump_operating_status": ("chilled_water_screening_pump_operating_status", "1", "1"),
    "chiller_operating_status": ("chilled_water_screening_chiller_operating_status", "1", "1"),
    "chiller_electric_current": ("chiller_electric_current", "A", "A"),
    "chiller_electric_power": ("chiller_electric_power", "kW", "W"),
    "chilled_water_volume_flow_rate": ("chilled_water_volume_flow_rate", "L/s", "m3/s"),
    "operating_status": ("chilled_water_screening_resolved_operating_status", "1", "1"),
}


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def closed(properties, required=None):
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": properties,
        "required": list(properties) if required is None else required,
    }


def ref(name):
    return {"$ref": name + ".schema.json"}


def nullable(value):
    return {"anyOf": [value, {"type": "null"}]}


def main():
    text = {"type": "string"}
    evidence = {"type": "string", "minLength": 1}
    key = nullable({"type": "string", "pattern": "^[^\\u0000]*$"})
    identity = {"type": "string", "minLength": 1, "pattern": "^[^\\u0000]+$"}
    cell = nullable({"type": "number"})
    tick = {
        "type": "string",
        "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\\.[0-9]{1,6}0*)?(?:Z|\\+00:00)$",
    }
    roles = {}
    for i, (role, (_, source, canonical)) in enumerate(ROLES.items()):
        roles[role] = closed(
            {
                "column": {"enum": [role] if i < 2 else [role, None]},
                "unit": {"enum": list(dict.fromkeys([source, canonical]))},
            }
        )
    qualification = closed(
        {
            "qualificationKind": {"enum": ["synthetic-hand-fixture", "site-reviewed"]},
            **{
                name: evidence
                for name in [
                    "siteRef",
                    "analysisBoundaryRef",
                    "temperatureStationEvidence",
                    "waterCircuitEvidence",
                    "resolvedProofProvenance",
                ]
            },
        }
    )
    binding = closed(
        {
            "hardwareRef": identity,
            "sourceEquipmentId": key,
            "physicalQualification": qualification,
            "roles": closed(roles),
        }
    )
    parameters = closed(
        {
            "adapter": {"const": "source-tuner-v1"},
            "pollSeconds": {"type": "number", "minimum": 1},
            "overrides": {
                "type": "object",
                "description": "Ordered source overrides. Alias removal precedes consumed-value finite/kind checks; no global rejection of ignored old values.",
            },
        }
    )
    columns = closed({role: {"type": "array", "items": cell} for role in ROLES})
    row = closed({"equipment_id": key, "timestamp_utc": tick, **{role: cell for role in ROLES}})
    common = {
        "profileId": {"const": PROFILE},
        "ruleId": {"const": RULE},
        "units": {"enum": ["source-units-v1", "canonical-si-v1"]},
        "parameterization": ref("parameterization"),
    }
    bound = closed(
        {
            **common,
            "adapter": {"const": "bound-series-v1"},
            "binding": ref("binding"),
            "timestampUtc": {"type": "array", "items": tick},
            "columns": ref("columns"),
        }
    )
    history = closed(
        {
            **common,
            "adapter": {"const": "source-history-v1"},
            "bindings": {"type": "array", "items": ref("binding")},
            "rows": {"type": "array", "items": ref("row")},
        }
    )
    decimal = {"type": "string", "pattern": "^-?[0-9]+(?:\\.[0-9]+)?$"}
    aggregate = closed(
        {
            "equipment_id": key,
            "fault_hours": nullable(decimal),
            "covered_hours": decimal,
            "active_hours": decimal,
            "fault_pct": nullable(decimal),
        }
    )
    group = closed(
        {"equipmentId": identity, "sourceEquipmentId": key, "aggregate": ref("aggregate")}
    )
    response = {
        "oneOf": [
            closed(
                {
                    "profileId": {"const": PROFILE},
                    "equipmentId": identity,
                    "aggregate": nullable(ref("aggregate")),
                }
            ),
            closed({"profileId": {"const": PROFILE}, "groups": {"type": "array", "items": group}}),
        ]
    }
    codes = [
        "profile_unavailable",
        "rule_identity",
        "request_shape",
        "strict_json",
        "request_identity",
        "binding",
        "columns",
        "timestamp",
        "numeric_cell",
        "source_parameters",
        "unit_conversion",
        "source_execution_error",
    ]
    error = closed(
        {
            "code": {"enum": codes},
            "path": text,
            "message": evidence,
            "sqlState": {"const": "22003"},
        },
        ["code", "path", "message"],
    )
    error["allOf"] = [
        {
            "if": {"properties": {"code": {"const": "source_execution_error"}}},
            "then": {"required": ["sqlState"]},
            "else": {"not": {"required": ["sqlState"]}},
        }
    ]
    diagnostic = closed(
        {"profileId": {"const": PROFILE}, "ruleId": {"const": RULE}, "error": error}
    )
    schemas = {
        "binding": binding,
        "parameterization": parameters,
        "columns": columns,
        "row": row,
        "aggregate": aggregate,
        "request": {"oneOf": [bound, history]},
        "response": response,
        "diagnostic": diagnostic,
    }
    for name, index in [("source-binding", 1), ("canonical-binding", 2)]:
        schemas[name] = {
            "allOf": [
                ref("binding"),
                {
                    "properties": {
                        "roles": {
                            "properties": {
                                role: {"properties": {"unit": {"const": units[index]}}}
                                for role, units in ROLES.items()
                            }
                        }
                    }
                },
            ]
        }
    schemas["request"]["allOf"] = []
    for mode, selected in [
        ("source-units-v1", "source-binding"),
        ("canonical-si-v1", "canonical-binding"),
    ]:
        schemas["request"]["allOf"].append(
            {
                "if": {"properties": {"units": {"const": mode}}, "required": ["units"]},
                "then": {
                    "properties": {"binding": ref(selected), "bindings": {"items": ref(selected)}}
                },
            }
        )
    for name, schema in schemas.items():
        dump(
            HERE / "schema-draft" / (name + ".schema.json"),
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "title": "UNREGISTERED CHW-1 " + name + " draft",
                "description": "Proposal only. Semantic requirements in PROPOSAL.md remain mandatory; no live registration.",
                **schema,
            },
        )
    dump(
        HERE / "roles-proposed.json",
        {
            "unregistered": True,
            "roles": [
                {
                    "sourceRole": role,
                    "canonicalRole": canonical,
                    "sourceUnit": source,
                    "canonicalUnit": unit,
                    "valueType": "number",
                    "ontologyMapping": None,
                    "rationale": "Explicit same-water-boundary binding; preserve numeric proof thresholds without widening Boolean operating_status or inferring topology/ontology.",
                }
                for role, (canonical, source, unit) in ROLES.items()
            ],
        },
    )
    languages = ("python", "rust", "sql", "r", "axon", "cdl")
    dump(
        HERE / "card-and-registry-proposed.json",
        {
            "unregistered": True,
            "futureSpecVersionProposal": "0.6.0",
            "id": RULE,
            "status": "draft",
            "equipmentKinds": ["chiller", "chwPlant"],
            "pipeline": {
                "chilledWaterLowDelta": {
                    "profileId": PROFILE,
                    "outputContractId": "oba-openfdd-chw-low-dt-aggregate-v1",
                    "sourceCommit": "16b34032255f76fc4ff527c094c1b63f6f7085bd",
                    "requestSchema": "chw-low-delta/v1/request.schema.json",
                    "responseSchema": "chw-low-delta/v1/response.schema.json",
                    "diagnosticSchema": "chw-low-delta/v1/diagnostic.schema.json",
                }
            },
            "profileConformanceLevel": 1,
            "globalCapabilities": {
                lang: {"status": "not_implemented", "path": None} for lang in languages
            },
            "profileCapabilities": {
                lang: {"status": "not_implemented", "path": None} for lang in languages
            },
            "membershipState": "pending reviewed literal public projections; no active manifest",
            "notesAndFigure": "Extend frozen original teaching/source-flow with explicit per-key qualification and source-vs-SI disclosure before registration.",
        },
    )


if __name__ == "__main__":
    main()
