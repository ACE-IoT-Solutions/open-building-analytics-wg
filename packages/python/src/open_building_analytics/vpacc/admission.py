"""Handwritten ordered private VPACC admission, from frozen source-only contract."""

from collections.abc import Mapping
from typing import Any, Never

from .primitives.errors import CodecError
from .primitives.finite import finite_number

POLICY = "oba-vpacc-6964-corrected-60s-v1"
CHANNELS: dict[str, Any] = {
    "vpacc.airflow": {
        "roles": {
            "flow": "terminal_air_volume_flow_rate",
            "flowSetpoint": "terminal_active_air_volume_flow_rate_setpoint",
            "occupied": "terminal_occupied_operation_status",
        },
        "units": ["m³/s", "m³/s", "1"],
        "flags": ["pressureIndependent"],
        "error": "signed-flow-minus-active-target-v1",
        "quantity": "volumeFlowRate",
        "unit": "m³/s",
    },
    "vpacc.zone-temperature": {
        "roles": {
            "zoneTemperature": "zone_air_temperature",
            "heatingSetpoint": "zone_heating_temperature_setpoint",
            "coolingSetpoint": "zone_cooling_temperature_setpoint",
            "occupied": "terminal_occupied_operation_status",
        },
        "units": ["°C", "°C", "°C", "1"],
        "flags": ["usableHeating"],
        "error": "zone-cold-negative-6994-eq5c-v1",
        "quantity": "temperatureDifference",
        "unit": "K",
    },
    "vpacc.reheat-differential": {
        "roles": {
            "upstreamTemperature": "terminal_reheat_entering_air_temperature_reference",
            "downstreamTemperature": "terminal_reheat_leaving_air_temperature_reference",
            "reheatCommand": "terminal_reheat_position_command",
            "occupied": "terminal_occupied_operation_status",
        },
        "units": ["°C", "°C", "%", "1"],
        "flags": ["reheatInstalled", "dischargeSensorInstalled"],
        "error": "closed-command-downstream-minus-upstream-v1",
        "quantity": "temperatureDifference",
        "unit": "K",
    },
}


class VPACCError(ValueError):
    """Typed VPACC admission failure with an owned code and JSON Pointer path."""

    def __init__(self, code: str, path: str) -> None:
        self.code, self.path = code, path
        super().__init__(f"{code} at {path}")


class NumberToken:
    """A JSON number lexeme; conversion is deferred to its consuming phase."""

    def __init__(self, token):
        self.token = token


def number(value):
    if isinstance(value, NumberToken):
        try:
            value = float(value.token)
        except (ValueError, OverflowError):
            return None
    try:
        return finite_number(value)
    except CodecError:
        return None


def pointer(parent, key):
    return parent + "/" + str(key).replace("~", "~0").replace("/", "~1")


def fail(code: str, path: str) -> Never:
    raise VPACCError(code, path)


def object_at(value, code, path):
    if not isinstance(value, Mapping):
        fail(code, path)
    return value


def extras(value, allowed, code, path):
    for key in sorted(set(value) - set(allowed), key=str):
        fail(code, pointer(path, key))


def field(value, key, check, code, path):
    if key not in value or not check(value[key]):
        fail(code, pointer(path, key))
    return value[key]


def nonblank(value):
    # Unicode 15.1 White_Space; retain identifiers without trimming/normalizing.
    whitespace = "\u0009\u000a\u000b\u000c\u000d\u0020\u0085\u00a0\u1680"
    whitespace += "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    whitespace += "\u2028\u2029\u202f\u205f\u3000"
    return isinstance(value, str) and any(point not in whitespace for point in value)


def admit(rule_id, params, binding):
    if not isinstance(rule_id, str) or rule_id not in CHANNELS:
        fail("unknown_rule", "/ruleId")
    cfg = CHANNELS[rule_id]
    if params is None:
        params = {}
    object_at(params, "invalid_parameter", "/params")
    floor = 0.0
    if "coverageFloor" in params:
        supplied_floor = number(params["coverageFloor"])
        if supplied_floor is None or not 0 <= supplied_floor <= 1:
            raise VPACCError("invalid_parameter", "/params/coverageFloor")
        floor = supplied_floor
    extras(params, ["coverageFloor"], "invalid_parameter", "/params")
    p, ic, ib, ca = (
        "/vpaccBinding",
        "invalid_configuration",
        "invalid_binding",
        "invalid_calibration",
    )
    b = object_at(binding, ic, p)
    field(b, "policyId", lambda x: isinstance(x, str) and x == POLICY, ic, p)
    field(b, "channel", lambda x: isinstance(x, str) and x == rule_id, ic, p)
    hardware = field(b, "hardwareId", nonblank, ib, p)
    s = field(b, "structural", lambda x: isinstance(x, Mapping), ic, p)
    flags = ["pressureIndependent", "usableHeating", "reheatInstalled", "dischargeSensorInstalled"]
    for key in cfg["flags"]:
        field(s, key, lambda x: type(x) is bool, ic, p + "/structural")
    for key in flags:
        if key in s and type(s[key]) is not bool:
            fail(ic, p + "/structural/" + key)
    extras(s, flags, ic, p + "/structural")
    e = field(b, "occupancyEncoding", lambda x: isinstance(x, Mapping), ic, p)
    field(
        e,
        "kind",
        lambda x: isinstance(x, str) and x in ("boolean", "numeric-zero-one"),
        ic,
        p + "/occupancyEncoding",
    )
    extras(e, ["kind"], ic, p + "/occupancyEncoding")
    for key, code in [("roles", ib), ("calibration", ca)]:
        if key not in b:
            fail(code, p + "/" + key)
    extras(
        b,
        [
            "policyId",
            "channel",
            "hardwareId",
            "structural",
            "occupancyEncoding",
            "roles",
            "calibration",
            "temperaturePair",
        ],
        ic,
        p,
    )
    available = all(s[key] for key in cfg["flags"])
    if not available:
        return cfg, floor, None
    if rule_id == "vpacc.reheat-differential":
        tp = p + "/temperaturePair"
        pair = object_at(b.get("temperaturePair"), ib, tp)
        field(
            pair,
            "kind",
            lambda x: isinstance(x, str)
            and x in ("own-reheat-path", "qualified-serving-AHU-approximation"),
            ib,
            tp,
        )
        field(pair, "description", nonblank, ib, tp)
        field(
            pair,
            "servingAhuId",
            lambda x: (
                (x is None or isinstance(x, str))
                and (pair["kind"] != "qualified-serving-AHU-approximation" or nonblank(x))
            ),
            ib,
            tp,
        )
        extras(pair, ["kind", "description", "servingAhuId"], ib, tp)
    rp = p + "/roles"
    roles = object_at(b["roles"], ib, rp)
    for role in cfg["roles"]:
        if role not in roles:
            fail(ib, pointer(rp, role))
    extras(roles, cfg["roles"], ib, rp)
    for (role, column), unit in zip(cfg["roles"].items(), cfg["units"]):
        rpath = pointer(rp, role)
        r = object_at(roles[role], ib, rpath)
        field(r, "unit", lambda x: isinstance(x, str) and x == unit, ib, rpath)
        field(r, "column", lambda x: isinstance(x, str) and x == column, ib, rpath)
        extras(r, ["unit", "column"], ib, rpath)
    cp = p + "/calibration"
    c = object_at(b["calibration"], ca, cp)
    identities = {
        "hardwareId": hardware,
        "channel": rule_id,
        "errorDefinition": cfg["error"],
        "quantity": cfg["quantity"],
        "unit": cfg["unit"],
        "cadenceSeconds": 60,
    }
    for key, expected in identities.items():
        if key == "cadenceSeconds":
            field(c, key, lambda x: number(x) == 60, ca, cp)
        else:
            field(c, key, lambda x: isinstance(x, str) and x == expected, ca, cp)
    values = {}
    for key in ["mu", "sigma", "kPlus", "kMinus", "hPlus", "hMinus"]:
        v = number(c.get(key))
        if (
            v is None
            or (key in ("sigma", "hPlus", "hMinus") and v <= 0)
            or (key in ("kPlus", "kMinus") and v < 0)
        ):
            fail(ca, cp + "/" + key)
        values[key] = v
    pr = cp + "/provenance"
    provenance = object_at(c.get("provenance"), ca, pr)
    field(
        provenance,
        "kind",
        lambda x: isinstance(x, str) and x in ("educational-hand-fixture", "commissioned"),
        ca,
        pr,
    )
    for key in ["trainingInterval", "estimator"]:
        field(provenance, key, nonblank, ca, pr)
    extras(provenance, ["kind", "trainingInterval", "estimator"], ca, pr)
    extras(c, list(identities) + list(values) + ["provenance"], ca, cp)
    return cfg, floor, values
