"""Strict canonical-input transport; no fault predicates or assessment projections."""

import csv
from datetime import datetime, timedelta, timezone
import math
from numbers import Real
from pathlib import Path
import re
from typing import Any

from .codec.clock import microseconds_from_float, parse_utc_microseconds
from .codec.errors import CodecError
from .codec.literals import finite_number, flow_wire, confirmation_wire

ASCII_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", re.ASCII)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class ProfileError(ValueError):
    """Typed refusal: no partial or fabricated assessment is returned."""

    def __init__(self, code: str, message: str, path: str = ""):
        super().__init__(message)
        self.code, self.path = code, path

    def envelope(self) -> dict[str, str]:
        return {"code": self.code, "path": self.path, "message": str(self)}


def number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        result = float(value)
    except OverflowError:
        return None
    return result if math.isfinite(result) else None


def csv_number(text: str) -> float | None:
    token = text.strip()
    return number(float(token)) if ASCII_NUMBER.fullmatch(token) else None


def read_csv(path: Path) -> tuple[list[str], dict[str, list[Any]]]:
    """Preserve original ISO text before any parser could truncate fractional evidence."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        headers = next(reader, None)
        if not headers or len(headers) != len(set(headers)) or "timestamp_utc" not in headers:
            raise ProfileError("invalid_columns", "Unique headers and timestamp_utc required")
        rows = list(reader)
    for index, row in enumerate(rows):
        if len(row) != len(headers):
            raise ProfileError(
                "invalid_shape", "CSV row width differs from headers", f"/rows/{index}"
            )
    clock = headers.index("timestamp_utc")
    return [row[clock] for row in rows], {
        name: [row[index] if name == "equipment_id" else csv_number(row[index]) for row in rows]
        for index, name in enumerate(headers)
        if index != clock
    }


def bind_inputs(profile: dict, timestamps: Any, columns: Any) -> tuple[list, list, dict]:
    if not isinstance(timestamps, (list, tuple)) or not isinstance(columns, dict):
        raise ProfileError("invalid_shape", "Expected timestamp array and column object")
    for name in sorted(profile["requiredColumns"]):
        if name not in columns:
            raise ProfileError(
                "missing_column", "Required source column absent", f"/columns/{name}"
            )
    if not all(isinstance(name, str) for name in columns):
        raise ProfileError("invalid_columns", "Column names must be strings", "/columns")
    for name in sorted(columns):
        values = columns[name]
        if (
            not isinstance(name, str)
            or not isinstance(values, (list, tuple))
            or len(values) != len(timestamps)
        ):
            raise ProfileError(
                "invalid_shape", "Every column must match clock length", f"/columns/{name}"
            )
    identities = columns.get("equipment_id", [])
    if any(value != identities[0] for value in identities[1:]):
        raise ProfileError(
            "invalid_input", "Source history must describe one equipment", "/columns/equipment_id"
        )
    ticks, dates = [], []
    for index, value in enumerate(timestamps):
        try:
            tick = (
                parse_utc_microseconds(value)
                if isinstance(value, str)
                else microseconds_from_float(value)
            )
            date = EPOCH + timedelta(microseconds=tick)
        except (CodecError, OverflowError) as error:
            raise ProfileError(
                getattr(error, "code", "invalid_timestamp"), str(error), f"/timestamps/{index}"
            ) from error
        if ticks and tick <= ticks[-1]:
            raise ProfileError(
                "invalid_timestamp", "Clock must strictly increase", f"/timestamps/{index}"
            )
        ticks.append(tick)
        dates.append(date)
    roles = profile["requiredColumns"] + profile["optionalColumns"]
    adapted = {}
    for role in roles:
        values = [number(value) for value in columns.get(role, [None] * len(ticks))]
        if profile["operands"]["wire." + role]["adapter"] == "multiply1000":
            try:
                values = [None if value is None else flow_wire(value) for value in values]
            except CodecError as error:
                raise ProfileError(error.code, str(error), f"/columns/{role}") from error
        adapted[role] = values
    rows = [
        ("equipment", date, *(adapted[role][i] for role in roles)) for i, date in enumerate(dates)
    ]
    return ticks, rows, adapted


def bind_parameters(profile: dict, parameters: Any) -> tuple[dict[str, float], float, dict]:
    if not isinstance(parameters, dict):
        raise ProfileError("invalid_parameters", "Parameters must be an object", "/params")
    metadata = profile["parameters"]
    if not all(isinstance(key, str) for key in parameters):
        raise ProfileError("invalid_parameters", "Parameter keys must be strings", "/params")
    for key in sorted(parameters):
        if key not in metadata:
            raise ProfileError("unknown_parameter", "Unknown canonical parameter", f"/params/{key}")
    overrides = {}
    for key, raw in parameters.items():
        meta = metadata[key]
        try:
            value = finite_number(raw)
            if not meta["canonicalMin"] <= value <= meta["canonicalMax"]:
                raise ProfileError(
                    "parameter_bounds", "Canonical parameter outside bounds", f"/params/{key}"
                )
            if meta["adapter"] == "multiply1000":
                value = flow_wire(value)
            elif meta["adapter"] == "divide60":
                value = confirmation_wire(value).minutes
            source = meta["source"]
            if not source["min"] <= value <= source["max"]:
                raise ProfileError(
                    "parameter_bounds", "Converted wire parameter outside bounds", f"/params/{key}"
                )
        except CodecError as error:
            raise ProfileError(error.code, str(error), f"/params/{key}") from error
        overrides[meta["wireKey"]] = value
    poll = overrides.pop("poll_seconds argument", metadata["pollSeconds"]["canonicalDefault"])
    diagnostics = {
        "explicitCanonicalOverrideKeys": sorted(parameters),
        "explicitWireOverrideKeys": sorted(overrides),
        "wireOverrides": dict(overrides),
        "pollSeconds": poll,
    }
    return overrides, poll, diagnostics
