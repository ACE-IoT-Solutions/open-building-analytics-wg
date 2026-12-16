"""Private strict lexical, physical binding, configuration and clock admission."""

import json
import math
from pathlib import Path
import re
from datetime import datetime, timezone
from typing import Any, NoReturn, cast

from .numeric import number

SPEC = Path(__file__).parent / "source"
RULES = {
    r["cardId"]: r
    for r in json.loads((SPEC / "szvav-definitions.json").read_text())["rules"]
}
ERRORS = {e["id"]: e for e in json.loads((SPEC / "error-policy.json").read_text())["orderedErrors"]}
FIELDS = json.loads((SPEC / "error-policy.json").read_text())["rootFieldOrder"]
BINDING = json.loads((SPEC / "unitary-binding.schema.json").read_text())
TRANSPORT = "oba-unitary-szvav-json-v1"
POLICY = "oba-g36-fcu-sz-60s-v1"


class Refusal(Exception):
    def __init__(self, kind, path):
        self.kind, self.path = kind, path


def pointer(s):
    return str(s).replace("~", "~0").replace("/", "~1")


def fail(kind, path) -> NoReturn:
    raise Refusal(kind, path)


def pairs(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError("duplicate")
        result[k] = v
    return result


def strings(value):
    if isinstance(value, str):
        if any(0xD800 <= ord(c) <= 0xDFFF for c in value):
            raise ValueError("surrogate")
    elif isinstance(value, dict):
        for k, v in value.items():
            strings(k)
            strings(v)
    elif isinstance(value, list):
        for v in value:
            strings(v)


def same_literal(value, expected):
    if isinstance(expected, list):
        return (
            isinstance(value, list)
            and len(value) == len(expected)
            and all(same_literal(a, b) for a, b in zip(value, expected))
        )
    if type(expected) in (int, float):
        return type(value) in (int, float) and value == expected
    return type(value) is type(expected) and value == expected


def schema_error(value: Any, schema: dict, path=""):
    """Small local binding-schema validator, preserving schema declaration order."""
    if "const" in schema and not same_literal(value, schema["const"]):
        return path
    if "enum" in schema and value not in schema["enum"]:
        return path
    kind = schema.get("type")
    valid = {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "boolean": type(value) is bool,
        "null": value is None,
        "number": number(value).value is not None,
    }
    if kind and not valid[kind]:
        return path
    if isinstance(value, dict):
        for k, s in schema.get("properties", {}).items():
            if k in schema.get("required", []) and k not in value:
                return path + "/" + pointer(k)
            if k in value:
                e = schema_error(value[k], s, path + "/" + pointer(k))
                if e is not None:
                    return e
        for k in schema.get("required", []):
            if k not in value:
                return path + "/" + pointer(k)
        if schema.get("additionalProperties") is False:
            for k in sorted(value):
                if k not in schema.get("properties", {}):
                    return path + "/" + pointer(k)
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            return path
        if schema.get("uniqueItems") and len(set(map(str, value))) != len(value):
            return path
        for i, v in enumerate(value):
            e = schema_error(v, schema.get("items", {}), path + "/" + str(i))
            if e is not None:
                return e
    if isinstance(value, str) and len(value) < schema.get("minLength", 0):
        return path
    if type(value) in (int, float):
        if not math.isfinite(cast(float, value)):
            return path
        if value < schema.get("minimum", -math.inf) or value > schema.get("maximum", math.inf):
            return path
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            return path
    if "oneOf" in schema:
        if sum(schema_error(value, s, path) is None for s in schema["oneOf"]) != 1:
            return path
    for s in schema.get("allOf", []):
        e = schema_error(value, s, path)
        if e is not None:
            return e
    if "if" in schema and schema_error(value, schema["if"], path) is None:
        return schema_error(value, schema.get("then", {}), path)
    return None


def bindings(binding, rule, equipment):
    e = schema_error(binding, BINDING)
    if e is not None:
        fail("binding", "/unitaryBinding" + e)
    for coil in ("heating", "cooling"):
        if binding[coil + "Installed"] != binding["coils"][coil]["installed"]:
            fail("binding", "/unitaryBinding/coils/" + coil)
    if binding["family"] != "szvav":
        fail("binding", "/unitaryBinding/family")
    if binding["hardwareId"] != equipment:
        fail("binding", "/unitaryBinding/hardwareId")
    c = rule["pipeline"]["unitary"]["condition"]
    if (
        "MATInstalled" in rule.get("structuralRequirements", []) or c == 6
    ) and "MATInstalled" not in binding:
        fail("binding", "/unitaryBinding/MATInstalled")
    if c == 6 and binding.get("method") not in ("thermalRatio", "airflowStation"):
        fail("binding", "/unitaryBinding/method")
    if (
        any(
            v.get("columnSymbol") == "O" and v["stage"] == "held-mean"
            for v in rule["operands"].values()
        )
        and "outdoorTemperatureReference" not in binding
    ):
        fail("binding", "/unitaryBinding/outdoorTemperatureReference")
    if c in (14, 15):
        if "referenceStations" not in binding:
            fail("binding", "/unitaryBinding/referenceStations")
        ref = binding["referenceStations"]
        if ref["path"] != ("own cooling coil" if c == 14 else "own heating coil"):
            fail("binding", "/unitaryBinding/referenceStations/path")
        if ref["enteringColumn"] == ref["leavingColumn"]:
            fail("binding", "/unitaryBinding/referenceStations/leavingColumn")
    return c


def admit(rule, text):
    d: Any = {}
    try:
        if type(text) is not str:
            raise ValueError("not text")
        d = json.loads(
            text,
            object_pairs_hook=pairs,
            parse_int=float,
            parse_float=float,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError("constant")),
        )
        strings(d)
    except (ValueError, TypeError, RecursionError):
        fail("json", "")
    if not isinstance(d, dict):
        fail("root", "")
    for k in FIELDS:
        if k not in d:
            fail("root.fields", "/" + k)
    for k in sorted(d):
        if k not in FIELDS:
            fail("root.fields", "/" + pointer(k))
    for k, value, kind in [("transportId", TRANSPORT, "transport"), ("policyId", POLICY, "policy")]:
        if d[k] != value:
            fail(kind, "/" + k)
    if not isinstance(d["equipmentId"], str) or not d["equipmentId"]:
        fail("equipment", "/equipmentId")
    b = d["unitaryBinding"]
    c = bindings(b, rule, d["equipmentId"])
    if b["hardwareId"] != d["equipmentId"]:
        fail("binding", "/unitaryBinding/hardwareId")
    banks = {v["columnSymbol"] for v in rule["operands"].values() if v["stage"] == "held-mean"}
    mapping = {k: k for k in banks}
    for coil, symbol in [("heating", "H"), ("cooling", "C")]:
        if b[coil + "Installed"]:
            mapping[symbol] = b["coils"][coil]["commandColumn"]
    if c in (14, 15):
        symbols = ("CE", "CL") if c == 14 else ("HE", "HL")
        mapping.update(
            zip(
                symbols,
                [b["referenceStations"]["enteringColumn"], b["referenceStations"]["leavingColumn"]],
            )
        )
    channels = {("bank", k): v for k, v in mapping.items()}
    for k, v in rule["operands"].items():
        if v["stage"] == "current":
            symbol = v["columnSymbol"]
            channels[("bank", symbol)] = mapping.get(symbol, symbol)
    channels.update(
        {
            ("control", "proof"): b["proof"]["column"],
            ("control", "suppression"): b["operatorSuppression"]["column"],
            ("control", "mode"): b["servedGroups"]["latestModeChangedColumn"],
            ("control", "damper"): b["outdoorTopology"]["damperColumn"],
            ("control", "minimum"): b["outdoorTopology"]["minimumEndpoint"]["column"],
        }
    )
    if c == 6:
        flow = b["totalFlow"]
        for role, column in [
            ("active", b["activeMinimumDemand"]["column"]),
            (
                "station",
                b["outdoorFlowStation"]["column"] if b["method"] == "airflowStation" else None,
            ),
            ("total", flow.get("column")),
            ("fan", flow.get("fanSpeedColumn")),
            ("max", flow.get("MaxCoolSpeed", {}).get("column")),
        ]:
            if column:
                channels[("flow", role)] = column
    if len(channels.values()) != len(set(channels.values())):
        fail("binding", "/unitaryBinding")
    parameters = d["parameters"]
    if not isinstance(parameters, dict):
        fail("parameters", "/parameters")
    descriptors = {
        p["name"]: p for p in rule["parameters"] if p["name"] != "allMeasurementWindowSeconds"
    }
    p = {}
    for k in sorted(set(parameters) | set(descriptors)):
        s = descriptors.get(k)
        v = parameters.get(k, s.get("default") if s else None)
        n = number(v).value
        if s is None or n is None or not s["min"] <= n <= s["max"]:
            fail("parameters", "/parameters/" + pointer(k))
        p[k] = n
    banks = {v["columnSymbol"] for v in rule["operands"].values() if v["stage"] == "held-mean"}
    if "O" in banks:
        if "outdoorTemperatureReference" not in b:
            fail("binding", "/unitaryBinding/outdoorTemperatureReference")
        if "eO" in p and p["eO"] != b["outdoorTemperatureReference"]["nominalAllowanceK"]:
            fail("parameters", "/parameters/eO")
    if c in (14, 15) and p["includedFanRise"] != b["referenceStations"]["includedFanRiseK"]:
        fail("parameters", "/parameters/includedFanRise")
    w = d["measurementWindowsSeconds"]
    if not isinstance(w, dict):
        fail("windows", "/measurementWindowsSeconds")
    for k in sorted(w):
        if k not in banks or number(w[k]).value is None or w[k] < 0:
            fail("windows", "/measurementWindowsSeconds/" + pointer(k))
    windows = {k: w.get(k, 300.0) for k in banks}
    ts = d["timestampsUtc"]
    if not isinstance(ts, list):
        fail("columns", "/timestampsUtc")
    columns = d["columns"]
    if not isinstance(columns, dict):
        fail("columns", "/columns")
    for k in sorted(columns):
        a = columns[k]
        path = "/columns/" + pointer(k)
        if not k or not isinstance(a, list) or len(a) != len(ts):
            fail("columns", path)
        for i, v in enumerate(a):
            if isinstance(v, (dict, list)):
                fail("columns", path + "/" + str(i))
    times = []
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    for i, t in enumerate(ts):
        try:
            if not isinstance(t, str) or not re.fullmatch(
                r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", t
            ):
                raise ValueError("clock")
            delta = datetime.fromisoformat(t) - epoch
            us = (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
            if times and (us <= times[-1] or (us - times[-1]) % 60000000):
                raise ValueError("grid")
            times.append(us)
        except ValueError:
            fail("clock", "/timestampsUtc/" + str(i))
    if "equipment_id" in columns:
        for i, v in enumerate(columns["equipment_id"]):
            if type(v) is not str or v != d["equipmentId"]:
                fail("equipment", "/columns/equipment_id/" + str(i))
    omitted = any(not b.get(k, False) for k in rule.get("structuralRequirements", []))
    if not omitted:
        required = set(channels.values())
        if c == 6 and not b["MATInstalled"]:
            required.discard("M")
        for k in sorted(required):
            if k not in columns:
                fail("required.column", "/columns/" + pointer(k))
    return d, c, p, windows, mapping, times, omitted
