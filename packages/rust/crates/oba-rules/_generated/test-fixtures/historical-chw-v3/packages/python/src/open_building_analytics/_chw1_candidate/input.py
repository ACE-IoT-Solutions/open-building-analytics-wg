"""Explicit source rows and exact per-equipment UTC clock admission."""

from dataclasses import dataclass
from math import isfinite

from ..openfdd_profile._codec import CodecError, parse_utc_microseconds
from .errors import Chw1Error

ROLES = (
    "supply_chilled_water_temperature",
    "return_chilled_water_temperature",
    "chilled_water_pump_command",
    "pump_operating_status",
    "chiller_operating_status",
    "chiller_electric_current",
    "chiller_electric_power",
    "chilled_water_volume_flow_rate",
    "operating_status",
)


def closed(value, required, code, path):
    if not isinstance(value, dict) or set(value) != set(required):
        raise Chw1Error(code, path, "Expected exact explicit source members")
    return value


def finite(value, code, path):
    if type(value) not in (int, float):
        raise Chw1Error(code, path, "Expected finite binary64 number")
    try:
        number = float(value)
    except (ValueError, OverflowError) as error:
        raise Chw1Error(code, path, "Expected finite binary64 number") from error
    if not isfinite(number):
        raise Chw1Error(code, path, "Expected finite binary64 number")
    return number


@dataclass(frozen=True)
class Row:
    equipment: str | None
    tick: int
    cells: dict[str, float | None]


def prepare(root):
    closed(root, ("pollSeconds", "sourceTunerOverrides", "rows"), "request_shape", "")
    if not isinstance(root["rows"], list):
        raise Chw1Error("request_shape", "/rows", "Expected source row array")
    groups = {}
    seen = set()
    for i, row in enumerate(root["rows"]):
        path = f"/rows/{i}"
        closed(row, ("equipment_id", "timestamp_utc", *ROLES), "columns", path)
        identity = row["equipment_id"]
        if identity is not None and (not isinstance(identity, str) or "\0" in identity):
            raise Chw1Error(
                "equipment_identity", path + "/equipment_id", "Expected PG text or NULL"
            )
        try:
            tick = parse_utc_microseconds(row["timestamp_utc"])
        except CodecError as error:
            raise Chw1Error("timestamp", path + "/timestamp_utc", str(error)) from error
        if (identity, tick) in seen:
            raise Chw1Error("timestamp", path + "/timestamp_utc", "Duplicate equipment clock")
        seen.add((identity, tick))
        cells = {
            role: None
            if row[role] is None
            else finite(row[role], "numeric_cell", path + "/" + role)
            for role in ROLES
        }
        groups.setdefault(identity, []).append(Row(identity, tick, cells))
    return [
        (identity, sorted(rows, key=lambda row: row.tick))
        for identity, rows in sorted(
            groups.items(), key=lambda pair: (pair[0] is not None, pair[0])
        )
    ]
