"""Trusted immutable profile bindings; caller cards never configure numerical semantics."""

from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
import json
from typing import Any
from ._codec import CodecError
from ._codec.literals import finite_number

PROFILE_ID = "openfdd-postgres-16b34032-v1"
BINDINGS_SHA256 = "98c7a79a737e4007161885124b1c82629a5ae1ab4c02ac950c6cc622222b2bd6"


@lru_cache(maxsize=1)
def registry() -> dict[str, Any]:
    body = files(__package__).joinpath("bindings.json").read_bytes()
    if sha256(body).hexdigest() != BINDINGS_SHA256:
        raise CodecError(
            "invalid_profile_binding", "Packaged profile binding does not match its pin"
        )
    return json.loads(body)


def binding(card: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(card, dict):
        raise CodecError("invalid_card", "Expected a card object", "/card")
    if not isinstance(card.get("id"), str):
        raise CodecError("invalid_card", "Expected a rule identifier", "/card/id")
    record = next((p for p in registry()["rules"] if p["cardId"] == card.get("id")), None)
    if record is None:
        raise CodecError("unsupported_profile", "Unknown immutable source-profile rule", "/card/id")
    expected = {
        "profile": {
            "id": PROFILE_ID,
            "sourceRuleId": record["sourceRuleId"],
            "pollSecondsParameter": "pollSeconds",
        }
    }
    if card.get("family") != "openfdd" or card.get("pipeline") != expected:
        raise CodecError(
            "invalid_card", "Card does not bind this immutable source profile", "/card/pipeline"
        )
    if not isinstance(card.get("roles"), dict):
        raise CodecError("invalid_card", "Expected declared role bindings", "/card/roles")
    for kind, key in [("required", "requiredColumns"), ("optional", "optionalColumns")]:
        roles = card.get("roles", {}).get(kind)
        if not isinstance(roles, list) or len(roles) != len(record[key]):
            raise CodecError(
                "invalid_card", "Card role bindings differ from the profile", "/card/roles"
            )
        units = {}
        for role in roles:
            if not isinstance(role, dict) or not isinstance(role.get("name"), str):
                raise CodecError("invalid_card", "Invalid card role", "/card/roles")
            if role["name"] in units:
                raise CodecError("invalid_card", "Duplicate card role", "/card/roles")
            units[role["name"]] = role.get("unit")
        expected_units = {
            name: record["operands"]["wire." + name]["canonicalUnit"] for name in record[key]
        }
        if units != expected_units:
            raise CodecError(
                "invalid_card", "Card roles/units differ from the profile", "/card/roles"
            )
    parameters = card.get("parameters")
    if not isinstance(parameters, list) or len(parameters) != len(record["parameters"]):
        raise CodecError("invalid_card", "Card parameters differ from profile", "/card/parameters")
    names = set()
    for parameter in parameters:
        if not isinstance(parameter, dict) or not isinstance(parameter.get("name"), str):
            raise CodecError("invalid_card", "Invalid card parameter", "/card/parameters")
        name = parameter["name"]
        if name in names or name not in record["parameters"]:
            raise CodecError("invalid_card", "Unknown/duplicate card parameter", "/card/parameters")
        names.add(name)
        expected_parameter = record["parameters"][name]
        try:
            valid = parameter.get("unit") == expected_parameter["canonicalUnit"] and all(
                finite_number(parameter.get(field)) == expected_parameter["canonical" + label]
                for field, label in [("default", "Default"), ("min", "Min"), ("max", "Max")]
            )
        except CodecError:
            valid = False
        if not valid:
            raise CodecError(
                "invalid_card",
                "Card parameter units/defaults/bounds changed",
                "/card/parameters/" + name,
            )
    return record
