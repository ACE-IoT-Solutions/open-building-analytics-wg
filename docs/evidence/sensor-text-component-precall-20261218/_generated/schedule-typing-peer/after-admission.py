"""Source wire admission only. Detector predicates and effective control arithmetic are SQL."""

from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import NoReturn, cast

from .clock import microtick
from .codec import Number
from .errors import PROFILE, Refusal

BASE = Path(__file__).parent
FIELDS = ("profile", "ruleId", "equipment", "timestampsUtc", "columns", "params", "pollSeconds")
SOURCES = {
    "SCHED-1": "sched-1",
    "SCHED-247": "sched-247",
    "SCHED-MOTOR-OFFHRS": "sched-motor-offhrs",
    "SHORT-CYCLE": "short-cycle",
}


def pointer(value):
    return value.replace("~", "~0").replace("/", "~1")


def finite_token(value):
    if type(value) is not Number:
        return None
    try:
        result = float(value)
    except (ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None


def nonzero_token(value):
    mantissa = str.__str__(value).lower().split("e", 1)[0]
    return any(char in "123456789" for char in mantissa)


@dataclass(frozen=True)
class Input:
    source: str
    equipment: dict
    clocks: list
    ticks: list
    columns: dict
    control_seeds: dict
    poll_seconds: float
    original: dict


class Admission:
    def __init__(self, request):
        self.request = request
        self.source = request.get("ruleId") if type(request) is dict else None
        if type(self.source) is not str:
            self.source = None
        policy = json.loads((BASE / "protocol/message-policy-v2.json").read_bytes())
        self.policy = {entry["code"]: entry for entry in policy["entries"]}

    def refuse(self, code, path) -> NoReturn:
        entry = self.policy[code]
        raise Refusal(self.source, entry["kind"], path, entry["message"])

    def keys(self, value, names, prefix, path, required=False):
        if type(value) is not dict:
            self.refuse(prefix + ".object", path)
        for key in sorted(set(value) - set(names)):
            code = (
                "request.unknown_member"
                if prefix in ("request", "equipment")
                else "column.unknown"
                if prefix == "columns"
                else "parameter.unknown"
            )
            self.refuse(code, path + "/" + pointer(key))
        if required:
            for key in names:
                if key not in value:
                    self.refuse("request.missing_member", path + "/" + key)

    def admit(self):
        request = self.request
        self.keys(request, FIELDS, "request", "", True)
        if type(request["profile"]) is not str or request["profile"] != PROFILE:
            self.refuse("profile.unknown", "/profile")
        source = request["ruleId"]
        if type(source) is not str or source not in SOURCES:
            self.refuse("rule.unknown", "/ruleId")
        registry = json.loads((BASE / "parameters" / (SOURCES[source] + ".json")).read_bytes())
        equipment = request["equipment"]
        self.keys(equipment, ("id", "kind", "siteId", "bindingWitness"), "equipment", "/equipment")
        for name, code in [
            ("id", "equipment.id"),
            ("kind", "equipment.kind"),
            ("siteId", "equipment.site"),
            ("bindingWitness", "equipment.binding"),
        ]:
            if type(equipment.get(name)) is not str or not equipment[name]:
                self.refuse(code, "/equipment/" + name)
            if name == "kind" and equipment[name] not in registry["registryEquipmentKinds"]:
                self.refuse(code, "/equipment/kind")
        clocks = request["timestampsUtc"]
        if type(clocks) is not list:
            self.refuse("clock.array", "/timestampsUtc")
        if not clocks:
            self.refuse("clock.empty", "/timestampsUtc")
        ticks = []
        for index, clock in enumerate(clocks):
            path = f"/timestampsUtc/{index}"
            tick = microtick(clock, path, self.refuse)
            if ticks and tick <= ticks[-1]:
                self.refuse("clock.order", path)
            ticks.append(tick)
        roles = set(registry["declaredRoles"]) | set(registry["actualSqlRoles"])
        columns = request["columns"]
        self.keys(columns, roles, "columns", "/columns")
        prepared: dict[str, list[float | str | None]] = {}
        for role in sorted(columns):
            values = columns[role]
            path = "/columns/" + pointer(role)
            if type(values) is not list:
                self.refuse("column.array", path)
            if len(values) != len(ticks):
                self.refuse("column.length", path)
            prepared[role] = []
            for index, value in enumerate(values):
                item = path + "/" + str(index)
                if value is None:
                    prepared[role].append(None)
                elif role == "occupancy_status" and type(value) is str:
                    prepared[role].append(value)
                elif type(value) is Number:
                    number = finite_token(value)
                    if number is None or (number == 0 and nonzero_token(value)):
                        self.refuse("cell.numeric", item)
                    prepared[role].append(
                        str.__str__(value) if role == "occupancy_status" else number
                    )
                else:
                    self.refuse(
                        "cell.occupancy" if role == "occupancy_status" else "cell.numeric", item
                    )
        for role in roles:
            prepared.setdefault(role, cast(list[float | str | None], [None] * len(ticks)))
        metadata = registry["registryParameters"]
        self.keys(request["params"], metadata, "params", "/params")
        seeds = {}
        for key in sorted(request["params"]):
            value = finite_token(request["params"][key])
            if value is None or not metadata[key]["min"] <= value <= metadata[key]["max"]:
                self.refuse("parameter.value", "/params/" + pointer(key))
        for key, definition in metadata.items():
            seeds[key] = cast(
                float,
                (
                    finite_token(request["params"][key])
                    if key in request["params"]
                    else float(definition["default"])
                ),
            )
        poll = finite_token(request["pollSeconds"])
        if poll is None or poll < 1:
            self.refuse("poll.value", "/pollSeconds")
        return Input(source, equipment, clocks, ticks, prepared, seeds, cast(float, poll), request)
