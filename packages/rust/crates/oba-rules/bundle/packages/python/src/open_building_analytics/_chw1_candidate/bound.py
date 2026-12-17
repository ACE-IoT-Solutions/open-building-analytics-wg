"""Explicit single-equipment commissioning boundary; no inferred bindings or sorting."""

from .admission import PROFILE, decode, preflight
from .engine import group
from .errors import Chw1Error
from .input import ROLES, closed, prepare
from .parameters import prepare as parameters

WHITE_SPACE25 = "\u0009\u000a\u000b\u000c\u000d\u0020\u0085\u00a0\u1680" + "".join(
    chr(code) for code in (*range(0x2000, 0x200B), 0x2028, 0x2029, 0x202F, 0x205F, 0x3000)
)

UNITS = {
    "supply_chilled_water_temperature": "DEG_C",
    "return_chilled_water_temperature": "DEG_C",
    "chilled_water_pump_command": "1",
    "pump_operating_status": "1",
    "chiller_operating_status": "1",
    "chiller_electric_current": "A",
    "chiller_electric_power": "kW",
    "chilled_water_volume_flow_rate": "L/s",
    "operating_status": "1",
}


def evaluate_bound(selector, raw, binding, admission=None):
    preflight(selector, admission)
    closed(binding, ("hardwareRef", "sourceIdentity", "roles"), "binding", "/binding")
    hardware = binding["hardwareRef"]
    if not isinstance(hardware, str) or not hardware.strip(WHITE_SPACE25) or "\0" in hardware:
        raise Chw1Error("binding", "/binding/hardwareRef", "Expected explicit hardware identity")
    identity = binding["sourceIdentity"]
    if identity is not None and (not isinstance(identity, str) or "\0" in identity):
        raise Chw1Error("binding", "/binding/sourceIdentity", "Expected PG text or NULL")
    closed(binding["roles"], ROLES, "binding", "/binding/roles")
    for role, unit in UNITS.items():
        if binding["roles"][role] != {"sourceColumn": role, "sourceUnit": unit}:
            raise Chw1Error("binding", "/binding/roles/" + role, "Expected explicit source binding")
    root = decode(raw)
    groups = prepare(root)
    if len(groups) > 1 or (groups and groups[0][0] != binding["sourceIdentity"]):
        raise Chw1Error("binding", "/binding/sourceIdentity", "Source identity must match exactly")
    if groups:
        clocks = [row["timestamp_utc"] for row in root["rows"]]
        # Compare exact parsed ticks, not ISO text or float epoch values.
        from ..openfdd_profile._codec import parse_utc_microseconds

        ticks = [parse_utc_microseconds(token) for token in clocks]
        if any(b <= a for a, b in zip(ticks, ticks[1:])):
            raise Chw1Error("timestamp", "/rows", "Bound facade requires increasing clocks")
    selected = parameters(root)
    aggregate = group(*groups[0], selected) if groups else None
    return {"profileId": PROFILE, "equipmentId": hardware, "aggregate": aggregate}
