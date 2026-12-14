"""One-equipment, canonical-SI typed frame transport with exact UTC source clocks."""

from dataclasses import dataclass
from datetime import datetime
from numbers import Real
from typing import Any
import math
import pandas as pd
from ._codec import (
    CodecError,
    flow_wire,
    forward_intervals,
    microseconds_from_float,
    parse_utc_microseconds,
)


@dataclass(frozen=True)
class History:
    ticks: list[int]
    rows: list[dict[str, float | None]]
    intervals: list[tuple[int, bool]]


def scalar(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    return number if math.isfinite(number) else None


def clock(value: object) -> int:
    if isinstance(value, str):
        return parse_utc_microseconds(value)
    if isinstance(value, (pd.Timestamp, datetime)):
        if pd.isna(value) or value.tzinfo is None:
            raise CodecError("invalid_timestamp", "Expected an explicitly UTC timestamp")
        return parse_utc_microseconds(value.isoformat())
    return microseconds_from_float(value)


def normalize(profile: dict[str, Any], frame: pd.DataFrame) -> History:
    if not isinstance(frame, pd.DataFrame) or not frame.columns.is_unique:
        raise CodecError("invalid_input", "Expected a DataFrame with unique columns", "/columns")
    for name in profile["requiredColumns"]:
        if name not in frame.columns:
            raise CodecError("missing_column", "Missing required source column", "/columns/" + name)
    if len(frame) and isinstance(frame.index, pd.RangeIndex):
        raise CodecError(
            "invalid_timestamp", "Default RangeIndex is not an explicit source clock", "/rows/0"
        )
    if "equipment_id" in frame and frame["equipment_id"].nunique(dropna=False) > 1:
        raise CodecError(
            "invalid_input", "Source history must describe one equipment", "/columns/equipment_id"
        )
    ticks = []
    for index, stamp in enumerate(frame.index):
        try:
            ticks.append(clock(stamp))
        except CodecError as failure:
            code = "invalid_timestamp" if failure.code == "invalid_number" else failure.code
            raise CodecError(code, str(failure), f"/rows/{index}/timestamp_utc") from failure
    intervals = forward_intervals(ticks)
    columns = profile["requiredColumns"] + profile["optionalColumns"]
    values = {
        name: frame[name].tolist() if name in frame else [None] * len(frame) for name in columns
    }
    rows = []
    for index in range(len(frame)):
        row = {}
        for name in columns:
            value = scalar(values[name][index])
            if (
                value is not None
                and profile["operands"]["wire." + name]["adapter"] == "multiply1000"
            ):
                value = flow_wire(value)
            row[name] = value
        rows.append(row)
    return History(ticks, rows, intervals)
