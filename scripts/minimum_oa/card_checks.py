"""Metadata facts only: explicit registered roles, source defaults and unavailable targets."""

import json
import math

from scripts.minimum_oa.constants import LANGUAGES, PROFILE


def validate_content(card, root):
    roles = {
        r["name"]: r for r in json.loads((root / "spec/roles/oba-roles.json").read_bytes())["roles"]
    }
    required = ["mixed_air_temperature", "return_air_temperature", "outdoor_air_intake_temperature"]
    optional = [
        "outdoor_air_intake_minimum",
        "supply_fan_operating_status",
        "supply_fan_command",
        "operating_status",
    ]
    if [r["name"] for r in card["roles"]["required"]] != required or [
        r["name"] for r in card["roles"]["optional"]
    ] != optional:
        raise ValueError("Physical role membership/order differs")
    for role in card["roles"]["required"] + card["roles"]["optional"]:
        if (role["quantityKind"], role["unit"]) != (
            roles[role["name"]]["quantityKind"],
            roles[role["name"]]["unit"],
        ):
            raise ValueError("Card role unit differs from registered metadata")
    source_ids = {s["id"] for s in json.loads((root / "spec/sources.json").read_bytes())["sources"]}
    if any(source["id"] not in source_ids for source in card["sources"]):
        raise ValueError("Unknown card source")
    expected = {
        "pollSeconds": (300, 1, float.fromhex("0x1.fffffffffffffp+1023")),
        "confirmationSeconds": (900, 0, 3600),
        "minimumOutdoorAirPercent": (15, 5, 40),
        "minimumMarginPercentPoints": (5, 0, 20),
        "outdoorReturnGuardK": (1.222222, 0.277778, 3.333333),
        "requireRunProof": (1, 0, 1),
    }
    if len(card["parameters"]) != 6 or {p["name"] for p in card["parameters"]} != set(expected):
        raise ValueError("Card parameter membership differs")
    for parameter in card["parameters"]:
        values = tuple(parameter[k] for k in ["default", "min", "max"])
        if (
            any(type(value) not in (int, float) or not math.isfinite(value) for value in values)
            or values != expected[parameter["name"]]
            or parameter["defaultSource"] not in source_ids
        ):
            raise ValueError("Card source parameter/default differs")
    for language in LANGUAGES:
        record = card["implementations"][language]
        if (
            record["status"] != "not_implemented"
            or record["path"] is not None
            or set(record.get("profiles", {})) != {PROFILE}
        ):
            raise ValueError("Global OA capabilities must remain unavailable and exactly bound")
