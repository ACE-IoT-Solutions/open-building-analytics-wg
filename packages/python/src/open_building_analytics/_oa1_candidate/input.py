"""Explicit draft physical bindings, exact offset clocks and finite source columns."""

from datetime import datetime, timezone
from math import isfinite
import re

from .admission import Oa1Error, PROFILE, RULE

TEMPERATURES = ("mixed_air_temperature", "return_air_temperature", "outdoor_air_intake_temperature")
OPTIONAL = (
    "outdoor_air_intake_minimum",
    "supply_fan_operating_status",
    "supply_fan_command",
    "operating_status",
)
ROLES = TEMPERATURES + OPTIONAL
CLOCK = re.compile(
    r"\A([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.([0-9]{1,6}))?(Z|[+-][0-9]{2}:[0-9]{2})\Z"
)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def closed(value, required, optional, code, path):
    if (
        not isinstance(value, dict)
        or not set(required) <= value.keys()
        or value.keys() - set(required) - set(optional)
    ):
        raise Oa1Error(code, path, "Missing or unknown object members")
    return value


def finite(value, code, path):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise Oa1Error(code, path, "Expected finite binary64 numeric value")
    try:
        number = float(value)
    except (OverflowError, ValueError) as error:
        raise Oa1Error(code, path, "Expected finite binary64 numeric value") from error
    if not isfinite(number):
        raise Oa1Error(code, path, "Expected finite binary64 numeric value")
    return number


def binding(request):
    closed(
        request,
        ("profileId", "ruleId", "binding", "parameterization", "timestampUtc", "columns"),
        (),
        "request_shape",
        "",
    )
    if request["profileId"] != PROFILE or request["ruleId"] != RULE:
        raise Oa1Error("rule_identity", "", "Expected exact OA-1 profile/rule identity")
    bound = closed(
        request["binding"],
        ("equipmentId", "roles", "physicalQualification"),
        (),
        "binding",
        "/binding",
    )
    if not isinstance(bound["equipmentId"], str) or not bound["equipmentId"]:
        raise Oa1Error("binding", "/binding/equipmentId", "Expected explicit equipment identity")
    roles = closed(bound["roles"], ROLES, (), "binding", "/binding/roles")
    for role in ROLES:
        path = "/binding/roles/" + role
        record = closed(roles[role], ("column", "sourceUnit"), (), "binding", path)
        allowed = (role,) if role in TEMPERATURES else (role, None)
        unit = "DEG_C" if role in TEMPERATURES else "PERCENT" if role == OPTIONAL[0] else "boolean"
        if record["column"] not in allowed or record["sourceUnit"] != unit:
            raise Oa1Error("binding", path, "Expected explicit identity column and source unit")
    fields = (
        "fixtureOrSite",
        "mixingBoxId",
        "mixingTopologyEvidence",
        "temperatureStationEvidence",
        "supplyFanEvidence",
        "resolvedProofProvenance",
    )
    physical = closed(
        bound["physicalQualification"], fields, (), "binding", "/binding/physicalQualification"
    )
    if physical["fixtureOrSite"] not in ("synthetic-hand-fixture", "site-qualified"):
        raise Oa1Error(
            "binding", "/binding/physicalQualification/fixtureOrSite", "Unknown evidence kind"
        )
    for key in fields[1:]:
        if not isinstance(physical[key], str) or not physical[key]:
            raise Oa1Error(
                "binding", "/binding/physicalQualification/" + key, "Explicit evidence is required"
            )
    return bound


def clocks(values):
    if not isinstance(values, list):
        raise Oa1Error("clock", "/timestampUtc", "Expected explicit clock array")
    ticks = []
    for index, token in enumerate(values):
        path = f"/timestampUtc/{index}"
        match = CLOCK.fullmatch(token) if isinstance(token, str) else None
        if match is None:
            raise Oa1Error("clock", path, "Expected explicit ISO microsecond clock")
        try:
            offset = match[3]
            if offset != "Z":
                hour, minute = int(offset[1:3]), int(offset[4:6])
                if minute > 59 or hour > 14 or (hour == 14 and minute):
                    raise ValueError("Offset exceeds draft domain")
            stamp = datetime.fromisoformat(token.replace("Z", "+00:00")).astimezone(timezone.utc)
            delta = stamp - EPOCH
            tick = (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
        except (ValueError, OverflowError) as error:
            raise Oa1Error("clock", path, "Invalid calendar/UTC domain") from error
        if ticks and tick <= ticks[-1]:
            raise Oa1Error("clock_order", path, "Normalized clocks must strictly increase")
        ticks.append(tick)
    return ticks


def columns(request, bound, count):
    values = request["columns"]
    if not isinstance(values, dict) or values.keys() - set(ROLES):
        raise Oa1Error("columns", "/columns", "Unknown or invalid source columns")
    for role in ROLES:
        present = role in values
        if present != (bound["roles"][role]["column"] is not None):
            raise Oa1Error("columns", "/columns/" + role, "Bound column presence differs")
    for role in ROLES:
        if role in values and (not isinstance(values[role], list) or len(values[role]) != count):
            raise Oa1Error("column_length", "/columns/" + role, "Column length must equal clocks")
    normalized = {}
    for role in ROLES:
        normalized[role] = []
        source = values[role] if role in values else [None] * count
        assert isinstance(source, list)
        for index, value in enumerate(source):
            normalized[role].append(
                None if value is None else finite(value, "numeric_cell", f"/columns/{role}/{index}")
            )
    return [{role: normalized[role][i] for role in ROLES} for i in range(count)]
