"""Data-only closed four-ID schema proposal, leaving canonical Root untouched."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path("/tmp/oba-native-profiles-sql-portal-integration-20261216")
PROPOSAL = Path("/tmp/oba-sensor-python-profile-proposal-level2-20261218")


def main():
    before = (ROOT / "spec/rule-card.schema.json").read_bytes()
    schema = json.loads(before)
    proposed = deepcopy(schema)
    rows = json.loads((PROPOSAL / "receipt.json").read_bytes())["profiles"]
    ids = [r["id"] for r in rows]
    proposed["allOf"][0] = {
        "if": {"not": {"required": ["id"], "properties": {"id": {"enum": ids}}}},
        "then": proposed["allOf"][0],
    }
    proposed["properties"]["roles"]["properties"]["required"]["minItems"] = 0
    proposed["allOf"].append(
        {
            "if": {"required": ["id"], "properties": {"id": {"enum": ids}}},
            "else": {"properties": {"roles": {"properties": {"required": {"minItems": 1}}}}},
        }
    )
    proposed["properties"]["pipeline"]["oneOf"].append(
        {
            "type": "object",
            "required": ["sourceSensorSweeps"],
            "additionalProperties": False,
            "properties": {"sourceSensorSweeps": {"type": "object"}},
        }
    )
    proposed["properties"]["outputs"]["oneOf"].append(
        {
            "type": "object",
            "required": ["kind", "schema", "outputContractId", "conformanceLevel"],
            "additionalProperties": False,
            "properties": {
                "kind": {"const": "indexed-native-source-product"},
                "schema": {"const": "spec/sensor-sweeps/v1/response.schema.json"},
                "outputContractId": {"const": "oba-openfdd-sv-indexed-product-v1"},
                "conformanceLevel": {"const": 2},
            },
        }
    )
    for row in rows:
        rel = Path("rules/openfdd") / row["id"].removeprefix("openfdd.") / "card.yaml"
        default = json.loads((PROPOSAL / "postimages" / rel).read_bytes())
        active = json.loads((PROPOSAL / "positive-variants" / rel).read_bytes())
        verified = deepcopy(active)
        verified["implementations"]["python"]["profiles"][row["profileId"]]["status"] = "verified"
        proposed["allOf"].append(
            {
                "if": {"required": ["id"], "properties": {"id": {"const": row["id"]}}},
                "then": {
                    "properties": {
                        "family": {"const": "openfdd"},
                        "roles": {"const": default["roles"]},
                        "pipeline": {"const": default["pipeline"]},
                        "outputs": {"const": default["outputs"]},
                        "implementations": {
                            "oneOf": [
                                {"const": r["implementations"]} for r in [default, active, verified]
                            ]
                        },
                    }
                },
            }
        )
        proposed["allOf"].append(
            {
                "if": {
                    "required": ["implementations"],
                    "properties": {
                        "implementations": {
                            "required": ["python"],
                            "properties": {
                                "python": {
                                    "required": ["profiles"],
                                    "properties": {"profiles": {"required": [row["profileId"]]}},
                                }
                            },
                        }
                    },
                },
                "then": {"properties": {"id": {"const": row["id"]}}},
            }
        )
    for field, kind in [("pipeline", "sourceSensorSweeps"), ("outputs", "kind")]:
        probe = {"required": [field], "properties": {field: {"required": [kind]}}}
        if field == "outputs":
            probe["properties"][field]["properties"] = {
                kind: {"const": "indexed-native-source-product"}
            }
        proposed["allOf"].append({"if": probe, "then": {"properties": {"id": {"enum": ids}}}})
    raw = (json.dumps(proposed, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    out = PROPOSAL / "schema"
    out.mkdir(exist_ok=False)
    (out / "before.json").write_bytes(before)
    (out / "proposed.json").write_bytes(raw)

    def sha(body):
        return hashlib.sha256(body).hexdigest()

    (out / "receipt.json").write_text(
        json.dumps(
            {
                "scope": "SOURCE_ONLY_NOT_APPLIED",
                "beforeSha256": sha(before),
                "proposedSha256": sha(raw),
                "closedIds": ids,
                "baseRoleRelaxationReimposedForEveryOtherId": True,
                "newBranchesReverseGuarded": True,
                "globalCapsRemainNIM": True,
                "extraAllOfNodes": len(proposed["allOf"]) - len(schema["allOf"]),
            },
            indent=2,
        )
        + "\n"
    )
    print(
        json.dumps(
            {
                "before": sha(before),
                "proposed": sha(raw),
                "nodesAdded": len(proposed["allOf"]) - len(schema["allOf"]),
            }
        )
    )


if __name__ == "__main__":
    main()
