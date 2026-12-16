"""Closed blind protocol admission; numbers retain submitted decimal lexemes."""

import datetime as dt
import json
import math
import re
from decimal import Decimal
from pathlib import Path
from typing import Any, Never

PROFILE = "openfdd-schedule-runtime-pg17.12-source-v1"
SLUGS = {
    "SCHED-1": "sched-1",
    "SCHED-247": "sched-247",
    "SCHED-MOTOR-OFFHRS": "sched-motor-offhrs",
    "SHORT-CYCLE": "short-cycle",
}
ROOT = Path(__file__).parent
REG = {k: json.loads((ROOT / "parameters" / (v + ".json")).read_text()) for k, v in SLUGS.items()}


class Refusal(Exception):
    def __init__(self, kind, path, message):
        self.error = {"kind": kind, "path": path, "message": message}


def fail(kind, path, message) -> Never:
    raise Refusal(kind, path, message)


POLICY = {
    e["code"]: e
    for e in json.loads((ROOT / "protocol/message-policy-v2.json").read_text())["entries"]
}


def refusal(code, path) -> Never:
    e = POLICY[code]
    fail(e["kind"], path, e["message"])


def pointer(value):
    return value.replace("~", "~0").replace("/", "~1")


def keys(obj, names, prefix, path, required=False):
    if not isinstance(obj, dict):
        refusal(prefix + ".object", path)
    for k in sorted(set(obj) - set(names)):
        code = (
            "request.unknown_member"
            if prefix in ("request", "equipment")
            else ("column.unknown" if prefix == "columns" else "parameter.unknown")
        )
        refusal(code, path + "/" + pointer(k))
    if required:
        for k in names:
            if k not in obj:
                refusal("request.missing_member", path + "/" + k)


def finite(v):
    if isinstance(v, bool) or not isinstance(v, (Decimal, int, float)):
        return False
    try:
        return math.isfinite(float(v))
    except (OverflowError, ValueError):
        return False


def timestamp(s, path):
    if not isinstance(s, str):
        return refusal("clock.instant", path)
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d+))?Z", s)
    if m is None:
        return refusal("clock.instant", path)
    frac = m[2] or ""
    if any(c != "0" for c in frac[6:]):
        return refusal("clock.instant", path)
    try:
        v = dt.datetime.fromisoformat(m[1]).replace(microsecond=int((frac + "000000")[:6]))
    except ValueError:
        return refusal("clock.instant", path)
    delta = v - dt.datetime(1970, 1, 1)
    return (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds


def admit(req):
    fields = ["profile", "ruleId", "equipment", "timestampsUtc", "columns", "params", "pollSeconds"]
    keys(req, fields, "request", "", True)
    if req["profile"] != PROFILE:
        refusal("profile.unknown", "/profile")
    rule = req["ruleId"]
    if not isinstance(rule, str) or rule not in REG:
        refusal("rule.unknown", "/ruleId")
    reg = REG[rule]
    eq = req["equipment"]
    keys(eq, ["id", "kind", "siteId", "bindingWitness"], "equipment", "/equipment")
    for k, code in [
        ("id", "equipment.id"),
        ("kind", "equipment.kind"),
        ("siteId", "equipment.site"),
        ("bindingWitness", "equipment.binding"),
    ]:
        if not isinstance(eq.get(k), str) or not eq[k]:
            refusal(code, "/equipment/" + k)
        if k == "kind" and eq[k] not in reg["registryEquipmentKinds"]:
            refusal(code, "/equipment/kind")
    ts = req["timestampsUtc"]
    if not isinstance(ts, list):
        refusal("clock.array", "/timestampsUtc")
    if not ts:
        refusal("clock.empty", "/timestampsUtc")
    times = []
    for i, value in enumerate(ts):
        t = timestamp(value, f"/timestampsUtc/{i}")
        if times and t <= times[-1]:
            refusal("clock.order", f"/timestampsUtc/{i}")
        times.append(t)
    roles = set(reg["declaredRoles"]) | set(reg["actualSqlRoles"])
    cols = req["columns"]
    keys(cols, roles, "columns", "/columns")
    parsed: dict[str, Any] = {}
    for role in sorted(cols):
        values = cols[role]
        path = "/columns/" + pointer(role)
        if not isinstance(values, list):
            refusal("column.array", path)
        if len(values) != len(ts):
            refusal("column.length", path)
        parsed[role] = []
        for i, v in enumerate(values):
            if v is None:
                parsed[role].append(None)
            elif role == "occupancy_status" and isinstance(v, str):
                parsed[role].append(v)
            elif isinstance(v, Decimal):
                # History NUMBERs retain their original decimal witness until the
                # float8 gate. Occupancy NUMBER failures use cell.numeric as well.
                if not finite(v) or (v != 0 and float(v) == 0):
                    refusal("cell.numeric", path + "/" + str(i))
                parsed[role].append(str(v) if role == "occupancy_status" else float(v))
            else:
                refusal(
                    "cell.occupancy" if role == "occupancy_status" else "cell.numeric",
                    path + "/" + str(i),
                )
    for role in roles:
        parsed.setdefault(role, [None] * len(ts))
    registry_params = reg["registryParameters"]
    keys(req["params"], registry_params, "params", "/params")
    params = {}
    for k in sorted(req["params"]):
        v = req["params"][k]
        if not finite(v) or not registry_params[k]["min"] <= float(v) <= registry_params[k]["max"]:
            refusal("parameter.value", "/params/" + pointer(k))
    for k, metadata in registry_params.items():
        v = float(req["params"].get(k, metadata["default"]))
        if k == "confirm_seconds":
            v = v / 60 * 60
        params[k] = Decimal(str(int(v))) if v.is_integer() else Decimal(repr(v))
    if not finite(req["pollSeconds"]) or float(req["pollSeconds"]) < 1:
        refusal("poll.value", "/pollSeconds")
    return times, parsed, params


def decode(s):
    def constant(_):
        fail("request_shape", "", "Request must be strict JSON.")

    try:
        return json.loads(s, parse_float=Decimal, parse_int=Decimal, parse_constant=constant)
    except (ValueError, json.JSONDecodeError):
        fail("request_shape", "", "Request must be strict JSON.")
