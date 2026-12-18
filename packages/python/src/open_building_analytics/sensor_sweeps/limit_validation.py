"""Ordered source role-limit validation, independent of detector execution."""

from .text import source_repr

import math
from typing import cast
import re

QUANTITIES = {"absolute_temperature", "relative_humidity", "air_pressure", "volume_flow", "power"}
FIELDS = {"lo", "hi", "spike_delta", "flat_tol", "stale_tol", "rate_per_h"}
ROLE_KEYS = {"role", "quantity", *FIELDS, "source"}
DEFAULT_KEYS = {"flat_tol_temperature", "stale_tol_temperature", "rate_per_h", "flat_s", "stale_s"}
SERIES_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@-]{0,127}\Z")


class LimitShapeError(ValueError):
    """Owned static container refusal with a relative escaped field pointer."""

    def __init__(self, path: str, message: str):
        self.path = path
        super().__init__(message)


def escaped(token: str) -> str:
    return token.replace("~", "~0").replace("/", "~1")


def finite(value, name: str, positive=False, nullable=False):
    if value is None and nullable:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number, got {source_repr(value)}")
    if positive and value <= 0:
        raise ValueError(f"{name} must be > 0, got {source_repr(value)}")
    return float(value)


def limit(entry: dict, name: str) -> dict:
    quantity = entry["quantity"]
    if quantity not in QUANTITIES:
        raise ValueError(f"{name}: unknown quantity {source_repr(quantity)}")
    if not isinstance(entry["source"], str) or not entry["source"].strip():
        raise ValueError(f"{name}: source is required")
    low, high = (
        cast(float, finite(entry["lo"], name + ".lo")),
        cast(float, finite(entry["hi"], name + ".hi")),
    )
    if low >= high:
        raise ValueError(f"{name}: lo must be < hi")
    result = dict(role=entry["role"], quantity=quantity, lo=low, hi=high, source=entry["source"])
    for field in ["spike_delta", "flat_tol", "stale_tol", "rate_per_h"]:
        result[field] = finite(entry[field], name + "." + field, positive=True, nullable=True)
    return result


def validate(document: dict) -> dict:
    if not isinstance(document, dict) or document.get("version") != 1:
        raise ValueError("role limits: version must be 1")
    defaults = document.get("defaults")
    if not isinstance(defaults, dict) or set(defaults) != DEFAULT_KEYS:
        raise ValueError(
            "role limits: defaults must have exactly "
            + str(
                ["flat_tol_temperature", "stale_tol_temperature", "rate_per_h", "flat_s", "stale_s"]
            )
        )
    out_defaults = {
        name: finite(defaults[name], "defaults." + name, positive=True)
        for name in [
            "flat_tol_temperature",
            "stale_tol_temperature",
            "rate_per_h",
            "flat_s",
            "stale_s",
        ]
    }
    fallback = {}
    fallback_input = document.get("quantity_fallback") or {}
    if not isinstance(fallback_input, dict):
        raise LimitShapeError("/quantity_fallback", "Nonempty quantity_fallback must be an object")
    for quantity, raw in fallback_input.items():
        if quantity not in QUANTITIES:
            raise ValueError(f"quantity_fallback: unknown quantity {source_repr(quantity)}")
        if not isinstance(raw, dict):
            raise LimitShapeError(
                "/quantity_fallback/" + escaped(quantity),
                "A quantity fallback entry must be an object",
            )
        low, high = (
            cast(float, finite(raw.get("lo"), quantity + ".lo")),
            cast(float, finite(raw.get("hi"), quantity + ".hi")),
        )
        if low >= high:
            raise ValueError(f"quantity_fallback.{quantity}: lo must be < hi")
        fallback[quantity] = dict(
            lo=low,
            hi=high,
            spike=finite(raw.get("spike_delta"), quantity + ".spike_delta", positive=True),
        )
    roles = {}
    for entry in document.get("roles") or []:
        if not isinstance(entry, dict) or set(entry) != ROLE_KEYS:
            raise ValueError("role limits: each role needs exactly " + str(sorted(ROLE_KEYS)))
        name = entry["role"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError("role limits: role must be a non-empty string")
        if name in roles:
            raise ValueError(f"role limits: duplicate role {name!r}")
        roles[name] = limit(entry, name)
    sensors = {}
    for entry in document.get("sensors") or []:
        if not isinstance(entry, dict) or set(entry) != (ROLE_KEYS | {"series_id", "fields"}):
            raise ValueError(
                "sensor limits: each sensor needs exactly "
                + str(sorted(ROLE_KEYS | {"series_id", "fields"}))
            )
        identifier = entry["series_id"]
        if not isinstance(identifier, str) or SERIES_ID.fullmatch(identifier) is None:
            raise ValueError(f"sensor limits: invalid series id {source_repr(identifier)}")
        if identifier in sensors:
            raise ValueError(f"sensor limits: duplicate series id {source_repr(identifier)}")
        role = roles.get(entry["role"])
        if role is None:
            raise ValueError(f"sensor {identifier}: unknown role {source_repr(entry['role'])}")
        fields = entry["fields"]
        if (
            not isinstance(fields, list)
            or not fields
            or any(field not in FIELDS for field in fields)
        ):
            raise ValueError(
                f"sensor {identifier}: fields must name its own limits (lo, hi, spike_delta, flat_tol, stale_tol, rate_per_h)"
            )
        if entry["quantity"] != role["quantity"]:
            raise ValueError(
                f"sensor {identifier}: quantity {source_repr(entry['quantity'])} != role quantity {source_repr(role['quantity'])}"
            )
        sensors[identifier] = {
            **limit(entry, "sensor " + identifier),
            "series_id": identifier,
            "fields": sorted(set(fields)),
        }
    return dict(defaults=out_defaults, fallback=fallback, roles=roles, sensors=sensors)
