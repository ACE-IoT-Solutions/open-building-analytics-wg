"""SI quantity and point-specific parameter resolution, without inference of roles."""

import json
from pathlib import Path

DATA = Path(__file__).with_name("_source")
ALLOWLISTS = json.loads((DATA / "sensor_sweep_roles.json").read_text())
DEFAULT_DOCUMENT = json.loads((DATA / "sensor_sweep_limits.json").read_text())


def normalize(document: dict) -> dict:
    """Internal normalized view after wire/static validation; no scientific projection."""
    return {
        "defaults": {k: float(v) for k, v in document["defaults"].items()},
        "roles": {r["role"]: r for r in document["roles"]},
        "fallback": document.get("quantity_fallback", {}),
        "sensors": {r["series_id"]: r for r in document.get("sensors", [])},
    }


DEFAULTS = normalize(DEFAULT_DOCUMENT)


def quantity(role: str, table: dict) -> str | None:
    if role in table["roles"]:
        return table["roles"][role]["quantity"]
    lowered = role.strip().lower()
    for fragments, result in [
        (("humid", "-rh"), "relative_humidity"),
        (("static", "pressure", "-dp"), "air_pressure"),
        (("temp", "wetbulb", "dewpoint"), "absolute_temperature"),
    ]:
        if any(fragment in lowered for fragment in fragments):
            return result
    return None


def type_name(role: str) -> str:
    lowered = role.lower()
    for fragment, name in [
        ("humid", "Humidity"),
        ("pressure", "Pressure"),
        ("static", "Pressure"),
        ("flow", "Flow"),
        ("temp", "Temperature"),
        ("wetbulb", "Temperature"),
        ("dewpoint", "Temperature"),
    ]:
        if fragment in lowered:
            return name
    return "Pressure" if lowered.endswith("-dp") else "Other"


def unit_matches(unit: str | None, kind: str) -> bool:
    if unit is None or not str(unit).strip():
        return False
    raw = str(unit).strip()
    token = "".join(char for char in raw.lower() if char.isalnum())
    accepted = {
        "absolute_temperature": {"c", "degc", "celsius"},
        "relative_humidity": {
            "pct",
            "percent",
            "percent0100",
            "rh",
            "percentrelativehumidity",
            "percentrh",
        },
        "air_pressure": {"pa", "pascal"},
        "volume_flow": {"ls", "lpersec", "lsec"},
        "power": {"kw"},
    }
    return token in accepted.get(kind, set()) or kind == "relative_humidity" and "%" in raw


def expected_constant(role: str) -> bool:
    lowered = role.strip().lower()
    return lowered.endswith(("-sp", "_sp")) or any(
        token in lowered
        for token in ["status", "cmd", "command", "setpoint", "occupancy", "operating_mode_status"]
    )


def profile(
    role: str, table: dict, series_id: str | None, temperature_tolerance: float
) -> dict | None:
    kind = quantity(role, table)
    if kind is None or expected_constant(role):
        return None
    entry = table["roles"].get(role)
    base = entry if entry is not None else table["fallback"].get(kind)
    if base is None:
        return None
    result = {
        "quantity": kind,
        "lo": float(base["lo"]),
        "hi": float(base["hi"]),
        "spike_delta": base.get("spike_delta", base.get("spike")),
    }
    explicit = entry.get("flat_tol") if entry else None
    if kind == "absolute_temperature" and explicit == table["defaults"]["flat_tol_temperature"]:
        explicit = None
    result["flat_tol"] = (
        explicit
        if explicit is not None
        else float(temperature_tolerance)
        if kind == "absolute_temperature"
        else None
    )
    own = table["sensors"].get(series_id) if series_id else None
    if own is not None and own["role"] == role:
        for field in ["lo", "hi", "spike_delta", "flat_tol", "rate_per_h"]:
            if field in own["fields"] and own[field] is not None:
                result[field] = own[field]
    return result


def profiles(frame, rule_id: str, tolerance: float) -> dict[str, dict]:
    table = frame.attrs.get("sweep_limits")
    if not isinstance(table, dict):
        table = DEFAULTS
    units = frame.attrs.get("units_map")
    units = units if isinstance(units, dict) else {}
    identities = frame.attrs.get("series_ids")
    identities = identities if isinstance(identities, dict) else {}
    result = {}
    for role in ALLOWLISTS[rule_id]:
        item = profile(
            role, table, str(identities[role]) if identities.get(role) else None, tolerance
        )
        if item is not None and unit_matches(units.get(role), item["quantity"]):
            result[role] = item
    return result


def scale(parameters: dict, role: str, kind: str) -> float:
    value = parameters.get(kind + "_scale_" + type_name(role).lower(), 1.0)
    try:
        return float(value or 1.0)
    except (TypeError, ValueError):
        return 1.0
