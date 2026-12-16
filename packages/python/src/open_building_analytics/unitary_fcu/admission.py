"""Strict source-packet transport admission; no detector answers."""

import datetime as dt
import json
import math
from pathlib import Path
import re

BASE = Path(__file__).parent
RULES = {
    r["cardId"]: r
    for r in json.loads((BASE / "_generated" / "definitions.json").read_text())["rules"]
}
POLICY = "oba-g36-fcu-sz-60s-v1"
TRANSPORT = "oba-unitary-fcu-json-v1"
ERRORS = {e["id"]: e for e in json.loads((BASE / "errors.json").read_text())["orderedErrors"]}
FIELDS = json.loads((BASE / "errors.json").read_text())["rootFieldOrder"]
BINDING = json.loads((BASE / "binding.json").read_text())


class Refusal(Exception):
    def __init__(self, kind, path):
        e = ERRORS[kind]
        self.error = dict(code=e["code"], path=path, message=e["message"])


def fail(kind, path):
    raise Refusal(kind, path)


def ptr(key):
    return str(key).replace("~", "~0").replace("/", "~1")


def number(v):
    return type(v) is float and math.isfinite(v)


def pairs(items):
    out = {}
    for k, v in items:
        if k in out:
            raise ValueError("duplicate")
        out[k] = v
    return out


def unicode_check(v):
    if isinstance(v, str):
        v.encode("utf-8", errors="strict")
    elif isinstance(v, dict):
        for k, x in v.items():
            unicode_check(k)
            unicode_check(x)
    elif isinstance(v, list):
        for x in v:
            unicode_check(x)


def strict(raw):
    try:
        if type(raw) is not str:
            raise ValueError("text required")
        v = json.loads(
            raw,
            parse_int=float,
            parse_float=float,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
            object_pairs_hook=pairs,
        )
        unicode_check(v)
        return v
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError):
        fail("json", "")


def schema(v, s, path):
    """Small validator for the closed source binding schema vocabulary."""
    if "oneOf" in s:
        for branch in s["oneOf"]:
            try:
                schema(v, branch, path)
                break
            except Refusal:
                continue
        else:
            fail("binding", path)
    typ = s.get("type")
    ok = {
        "object": type(v) is dict,
        "array": type(v) is list,
        "string": type(v) is str,
        "boolean": type(v) is bool,
        "number": number(v),
        "null": v is None,
    }
    if typ and not ok[typ]:
        fail("binding", path)

    def literal(a, b):
        if type(b) is bool:
            return type(a) is bool and a == b
        if isinstance(b, (int, float)):
            return number(a) and a == b
        if isinstance(b, list):
            return type(a) is list and len(a) == len(b) and all(literal(x, y) for x, y in zip(a, b))
        return type(a) is type(b) and a == b

    if "const" in s and not literal(v, s["const"]):
        fail("binding", path)
    if "enum" in s and not any(literal(v, x) for x in s["enum"]):
        fail("binding", path)
    if type(v) is str and len(v) < s.get("minLength", 0):
        fail("binding", path)
    if number(v):
        if (
            v < s.get("minimum", -math.inf)
            or v > s.get("maximum", math.inf)
            or v <= s.get("exclusiveMinimum", -math.inf)
        ):
            fail("binding", path)
    if type(v) is dict:
        props = s.get("properties", {})
        for k, sub in props.items():
            p = path + "/" + ptr(k)
            if k in v:
                schema(v[k], sub, p)
            elif k in s.get("required", []):
                fail("binding", p)
        for k in s.get("required", []):
            if k not in v:
                fail("binding", path + "/" + ptr(k))
        for k in sorted(v):
            if k not in props and s.get("additionalProperties") is False:
                fail("binding", path + "/" + ptr(k))
    if type(v) is list:
        if len(v) < s.get("minItems", 0) or (s.get("uniqueItems") and len(set(v)) != len(v)):
            fail("binding", path)
        for i, x in enumerate(v):
            schema(x, s.get("items", {}), path + "/" + str(i))
    for branch in s.get("allOf", []):
        try:
            schema(v, branch.get("if", {}), path)
        except Refusal:
            continue
        schema(v, branch.get("then", {}), path)


def admit(rule, raw):
    q = strict(raw)
    if type(q) is not dict:
        fail("root", "")
    for k in FIELDS:
        if k not in q:
            fail("root.fields", "/" + k)
    for k in sorted(q):
        if k not in FIELDS:
            fail("root.fields", "/" + ptr(k))
    for key, expected, kind in [
        ("transportId", TRANSPORT, "transport"),
        ("policyId", POLICY, "policy"),
    ]:
        if q[key] != expected:
            fail(kind, "/" + key)
    b = q["unitaryBinding"]
    if type(q["equipmentId"]) is not str or not q["equipmentId"]:
        fail("equipment", "/equipmentId")
    if type(b) is dict and "hardwareId" in b and b["hardwareId"] != q["equipmentId"]:
        fail("equipment", "/equipmentId")
    schema(b, BINDING, "/unitaryBinding")

    def bad(suffix):
        fail("binding", "/unitaryBinding/" + suffix)

    for coil in ("heating", "cooling"):
        if b[coil + "Installed"] != b["coils"][coil]["installed"]:
            bad(coil + "Installed")
    if b["family"] != "fcu":
        bad("family")
    n = rule["pipeline"]["unitary"]["condition"]
    structural = all(b.get(k) is True for k in rule["structuralRequirements"])
    if n in (4, 5) and "returnSensorInstalled" not in b:
        bad("returnSensorInstalled")
    if n in (4, 5) and structural and "temperatureGeometry" not in b:
        bad("temperatureGeometry")
    g = b.get("temperatureGeometry")
    if g:
        if n in (4, 5) and g["coilPath"] != ("cooling" if n == 4 else "heating"):
            bad("temperatureGeometry/coilPath")
        if g["returnSensor"] == g["supplySensor"]:
            bad("temperatureGeometry/supplySensor")
        if g["includedFanRiseK"] != (g["nominalPhysicalFanRiseK"] if g["pairIncludesFan"] else 0):
            bad("temperatureGeometry/includedFanRiseK")
    roles = [
        b["proof"]["column"],
        b["operatorSuppression"]["column"],
        b["servedGroups"]["latestModeChangedColumn"],
    ]
    roles += [x["commandColumn"] for x in b["coils"].values() if x["installed"]]
    operands = [
        x["columnSymbol"]
        for x in rule["operands"].values()
        if x["stage"] in ("current", "held-mean") and x.get("columnSymbol") not in ("H", "C")
    ]
    if len(set(roles + operands)) != len(roles + operands):
        fail("binding", "/unitaryBinding")
    defs = {x["name"]: x for x in rule["parameters"] if x["name"] != "allMeasurementWindowSeconds"}
    p = q["parameters"]
    if type(p) is not dict:
        fail("parameters", "/parameters")
    for k in sorted(p):
        if k not in defs or not number(p[k]) or not defs[k]["min"] <= p[k] <= defs[k]["max"]:
            fail("parameters", "/parameters/" + ptr(k))
    p = {k: p.get(k, float(v["default"])) for k, v in defs.items()}
    if g and "includedFanRise" in p and p["includedFanRise"] != g["includedFanRiseK"]:
        fail("parameters", "/parameters/includedFanRise")
    banks = sorted(
        {x["columnSymbol"] for x in rule["operands"].values() if x["stage"] == "held-mean"}
    )
    w = q["measurementWindowsSeconds"]
    if type(w) is not dict:
        fail("windows", "/measurementWindowsSeconds")
    for k in sorted(w):
        if k not in banks or not number(w[k]) or w[k] < 0:
            fail("windows", "/measurementWindowsSeconds/" + ptr(k))
    w = {k: w.get(k, 300.0) for k in banks}
    ts, cols = q["timestampsUtc"], q["columns"]
    if type(ts) is not list:
        fail("root", "/timestampsUtc")
    if type(cols) is not dict:
        fail("columns", "/columns")
    for k in sorted(cols):
        a = cols[k]
        path = "/columns/" + ptr(k)
        if not k or type(a) is not list or len(a) != len(ts):
            fail("columns", path)
        for i, v in enumerate(a):
            if type(v) in (dict, list):
                fail("columns", path + "/" + str(i))
    times = []
    epoch = dt.datetime(1970, 1, 1)
    for i, s in enumerate(ts):
        try:
            if type(s) is not str or not re.fullmatch(
                r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", s
            ):
                raise ValueError()
            d = dt.datetime.fromisoformat(s[:-1]) - epoch
            t = (d.days * 86400 + d.seconds) * 1000000 + d.microseconds
            if times and (t <= times[-1] or (t - times[-1]) % 60000000):
                raise ValueError()
            times.append(t)
        except ValueError:
            fail("clock", "/timestampsUtc/" + str(i))
    for i, v in enumerate(cols.get("equipment_id", [])):
        if type(v) is not str or v != q["equipmentId"]:
            fail("history.equipment", "/columns/equipment_id/" + str(i))
    if structural:
        for k in sorted(set(roles + operands)):
            if k not in cols:
                fail("required.column", "/columns/" + ptr(k))
    return q, b, p, w, times, structural
