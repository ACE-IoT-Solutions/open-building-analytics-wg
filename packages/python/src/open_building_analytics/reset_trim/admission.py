"""Ordered fixed-profile admission, independently transcribed from source/ABI."""

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any

from .transport import NumberToken

PROFILE = "openfdd-reset-trim-pg17.12-fixed-v1"
REQUEST_COUNT = "discharge_air_static_pressure_reset_request_count"
ROLES = frozenset(
    (
        "operating_status",
        "supply_fan_operating_status",
        "supply_fan_command",
        "discharge_air_temperature_setpoint",
        "outdoor_air_intake_temperature",
        "discharge_air_static_pressure",
        REQUEST_COUNT,
        "discharge_air_temperature",
        "weather_service_air_temperature",
        "discharge_air_static_pressure_setpoint",
    )
)
COMMON = {"confirm_min": (15.0, 0.0, 60.0), "require_run_proof": (1.0, 0.0, 1.0)}
CONTROLS = {
    "RESET-1": {
        **COMMON,
        "reset_err": (1.666667, 0.277778, 5.555556),
        "reset_oat_ref": (18.333333, 10.0, 26.666667),
        "reset_sat_at_ref": (11.111111, 7.222222, 18.333333),
        "reset_slope": (25.0, 5.0, 100.0),
    },
    "TRIM-1": {
        **COMMON,
        "confirm_min": (30.0, 0.0, 60.0),
        "duct_hi": (335.934, 124.42, 746.52),
        "request_lo": (1.0, 0.0, 10.0),
    },
}
TIME = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):"
    r"([0-9]{2})(?:\.([0-9]{1,6}))?Z\Z"
)


class Rejection(Exception):
    def __init__(self, code: str, path: str):
        self.code = code
        self.path = path


def pointer(key: str) -> str:
    return key.replace("~", "~0").replace("/", "~1")


def finite(value: Any, code: str, path: str) -> int | float:
    if isinstance(value, NumberToken):
        try:
            # Never materialize unbounded integer strings before a finiteness guard.
            number = float(value.text)
            if not math.isfinite(number):
                raise ValueError
            value = int(value.text) if value.integer else number
        except (ValueError, OverflowError):
            raise Rejection(code, path) from None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise Rejection(code, path)
    try:
        valid = math.isfinite(value)
    except OverflowError:
        valid = False
    if not valid:
        raise Rejection(code, path)
    return value


def instant(value: Any, path: str) -> int:
    if not isinstance(value, str) or not (match := TIME.fullmatch(value)):
        raise Rejection("timestamp", path)
    y, mo, d, h, mi, sec = map(int, match.groups()[:6])
    try:
        ordinal = date(y, mo, d).toordinal()
        if h > 23 or mi > 59 or sec > 59:
            raise ValueError
    except ValueError:
        raise Rejection("timestamp", path) from None
    micro = int((match.group(7) or "").ljust(6, "0"))
    return (((ordinal * 24 + h) * 60 + mi) * 60 + sec) * 1_000_000 + micro


@dataclass
class Row:
    equipment: str
    timestamp: str
    instant: int
    values: dict[str, float | None]
    index: int


def admit(request: Any) -> tuple[str, dict[str, int | float], list[Row]]:
    keys = {"profile_id", "rule_id", "poll_seconds", "parameters", "history"}
    if not isinstance(request, Mapping) or set(request) != keys:
        raise Rejection("shape", "")
    if request["profile_id"] != PROFILE:
        raise Rejection("profile", "/profile_id")
    rule = request["rule_id"]
    if not isinstance(rule, str) or rule not in CONTROLS:
        raise Rejection("rule", "/rule_id")
    poll = finite(request["poll_seconds"], "poll", "/poll_seconds")
    if poll < 1:
        raise Rejection("poll", "/poll_seconds")
    params = request["parameters"]
    if not isinstance(params, Mapping):
        raise Rejection("shape", "/parameters")
    params = dict(params)
    if "require_operational_gate" in params:
        alias = params.pop("require_operational_gate")
        params.setdefault("require_run_proof", alias)
    for old in ("minimum_active_coverage_pct", "startup_delay_min"):
        if old in params:
            raise Rejection("retired_parameter", "/parameters/" + old)
    controls = CONTROLS[rule]
    chosen = {key: entry[0] for key, entry in controls.items()}
    for key, value in params.items():
        path = "/parameters/" + pointer(key)
        if key not in controls:
            raise Rejection("unknown_parameter", path)
        value = finite(value, "parameter_number", path)
        _, low, high = controls[key]
        if not low <= value <= high:
            raise Rejection("parameter_range", path)
        chosen[key] = value
    history = request["history"]
    if not isinstance(history, list):
        raise Rejection("shape", "/history")
    rows = []
    for index, row in enumerate(history):
        path = f"/history/{index}"
        if not isinstance(row, Mapping) or set(row) != {"equipment_id", "timestamp_utc", "values"}:
            raise Rejection("shape", path)
        equipment = row["equipment_id"]
        if not isinstance(equipment, str) or not equipment:
            raise Rejection("equipment", path + "/equipment_id")
        clock = instant(row["timestamp_utc"], path + "/timestamp_utc")
        values = row["values"]
        if not isinstance(values, Mapping):
            raise Rejection("shape", path + "/values")
        admitted: dict[str, float | None] = {}
        for key, value in values.items():
            role_path = path + "/values/" + pointer(key)
            if key not in ROLES:
                raise Rejection("unknown_role", role_path)
            if value is not None:
                numeric = finite(value, "role_number", role_path)
                if key == REQUEST_COUNT and numeric < 0:
                    raise Rejection("request_count", role_path)
                value = float(numeric)
            admitted[key] = value
        rows.append(Row(equipment, row["timestamp_utc"], clock, admitted, index))
    seen = set()
    for row in rows:
        pair = (row.equipment, row.instant)
        if pair in seen:
            raise Rejection("duplicate_timestamp", f"/history/{row.index}/timestamp_utc")
        seen.add(pair)
    return rule, chosen, rows
