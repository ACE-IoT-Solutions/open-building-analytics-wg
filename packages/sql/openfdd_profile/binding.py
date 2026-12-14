"""Check selected teaching metadata binds the immutable SI profile, never configure SQL."""

from .codec.errors import CodecError
from .codec.literals import finite_number
from .source import PROFILE_ID
from .transport import ProfileError


def validate_card(card: object, profile: dict) -> None:
    expected_pipeline = {
        "profile": {
            "id": PROFILE_ID,
            "sourceRuleId": profile["sourceRuleId"],
            "pollSecondsParameter": "pollSeconds",
        }
    }
    if (
        not isinstance(card, dict)
        or card.get("id") != profile["cardId"]
        or card.get("family") != "openfdd"
        or card.get("pipeline") != expected_pipeline
    ):
        raise ProfileError("invalid_card", "Selected card does not bind this immutable profile")
    roles = card.get("roles")
    if not isinstance(roles, dict):
        raise ProfileError("invalid_card", "Missing immutable role bindings", "/roles")
    for kind, key in [("required", "requiredColumns"), ("optional", "optionalColumns")]:
        declared = roles.get(kind)
        if not isinstance(declared, list) or len(declared) != len(profile[key]):
            raise ProfileError(
                "invalid_card", "Role inventory differs from immutable profile", "/roles/" + kind
            )
        units = {}
        for role in declared:
            if (
                not isinstance(role, dict)
                or not isinstance(role.get("name"), str)
                or role["name"] in units
            ):
                raise ProfileError(
                    "invalid_card", "Malformed/duplicate role binding", "/roles/" + kind
                )
            units[role["name"]] = role.get("unit")
        expected = {
            name: profile["operands"]["wire." + name]["canonicalUnit"] for name in profile[key]
        }
        if units != expected:
            raise ProfileError(
                "invalid_card", "Role names or SI units differ from profile", "/roles/" + kind
            )
    parameters = card.get("parameters")
    if not isinstance(parameters, list) or len(parameters) != len(profile["parameters"]):
        raise ProfileError(
            "invalid_card", "Parameter inventory differs from immutable profile", "/parameters"
        )
    names = set()
    for parameter in parameters:
        if not isinstance(parameter, dict) or not isinstance(parameter.get("name"), str):
            raise ProfileError("invalid_card", "Malformed parameter metadata", "/parameters")
        name = parameter["name"]
        if name in names or name not in profile["parameters"]:
            raise ProfileError("invalid_card", "Unknown/duplicate parameter", "/parameters/" + name)
        names.add(name)
        expected = profile["parameters"][name]
        try:
            valid = parameter.get("unit") == expected["canonicalUnit"] and all(
                finite_number(parameter.get(field)) == expected["canonical" + suffix]
                for field, suffix in [("default", "Default"), ("min", "Min"), ("max", "Max")]
            )
        except CodecError:
            valid = False
        if not valid:
            raise ProfileError(
                "invalid_card",
                "Parameter units/defaults/bounds differ from profile",
                "/parameters/" + name,
            )
