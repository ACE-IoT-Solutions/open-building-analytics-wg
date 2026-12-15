"""Strict typed one-equipment SI transport and exact admitted microsecond clocks."""

from datetime import datetime
from numbers import Real
import csv
import math
import re
from pathlib import Path
import pandas as pd
from ..openfdd_profile._codec import (
    CodecError,
    forward_intervals,
    microseconds_from_float,
    parse_utc_microseconds,
)
from .contracts import ScreeningError

ASCII_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")


def cell(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        result = float(value)
    except (ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None


def csv_frame(path: str | Path) -> pd.DataFrame:
    """Optional standalone transport; no pandas decimal inference or equipment coercion."""
    with Path(path).open(newline="", encoding="utf-8") as stream:
        reader = csv.reader(stream)
        header = next(reader, [])
        if (
            not header
            or len(header) != len(set(header))
            or any(not name for name in header)
            or "timestamp_utc" not in header
        ):
            raise ScreeningError(
                "invalid_input",
                "Expected unique nonempty CSV headers and timestamp_utc",
                "/columns",
            )
        rows, stamps = [], []
        for index, row in enumerate(reader):
            if len(row) != len(header):
                raise ScreeningError(
                    "invalid_input", "CSV row width differs from header", f"/rows/{index}"
                )
            item = dict(zip(header, row, strict=True))
            stamps.append(item.pop("timestamp_utc"))
            result = {}
            for name, text in item.items():
                if name == "equipment_id":
                    result[name] = text
                else:
                    token = text.strip()
                    result[name] = cell(float(token)) if ASCII_NUMBER.fullmatch(token) else None
            rows.append(result)
    return pd.DataFrame(
        rows,
        columns=pd.Index([n for n in header if n != "timestamp_utc"]),
        index=pd.Index(stamps, dtype=object),
    )


def clock(value: object) -> int:
    if isinstance(value, str):
        return parse_utc_microseconds(value)
    if isinstance(value, (datetime, pd.Timestamp)):
        if pd.isna(value) or value.tzinfo is None:
            raise CodecError("invalid_timestamp", "Expected an explicit UTC clock")
        return parse_utc_microseconds(value.isoformat())
    return microseconds_from_float(value)


def normalize(
    rule: dict, frame: object, binding: dict
) -> tuple[list[int], list[dict], list[tuple[int, bool]]]:
    if (
        not isinstance(frame, pd.DataFrame)
        or not frame.columns.is_unique
        or any(not isinstance(n, str) or not n for n in frame.columns)
    ):
        raise ScreeningError(
            "invalid_input", "Expected a DataFrame with unique nonempty columns", "/columns"
        )
    mapping = binding["sourceRoleColumns"]
    for role in mapping:
        if role not in frame:
            raise ScreeningError(
                "missing_column", "Missing explicitly bound column", "/columns/" + role
            )
    if "equipment_id" in frame and any(
        not isinstance(v, str) or v != binding["equipmentId"]
        for v in frame["equipment_id"].tolist()
    ):
        raise ScreeningError(
            "invalid_input",
            "Equipment labels differ from the explicit binding",
            "/columns/equipment_id",
        )
    if len(frame) and isinstance(frame.index, pd.RangeIndex):
        raise ScreeningError(
            "invalid_timestamp",
            "Default RangeIndex is not an explicit clock",
            "/rows/0/timestamp_utc",
        )
    ticks = []
    for i, stamp in enumerate(frame.index):
        try:
            ticks.append(clock(stamp))
        except CodecError as error:
            code = "invalid_timestamp" if error.code == "invalid_number" else error.code
            raise ScreeningError(code, str(error), f"/rows/{i}/timestamp_utc") from error
    try:
        intervals = forward_intervals(ticks)
    except CodecError as error:
        raise ScreeningError(error.code, str(error), error.path) from error
    names = [r["name"] for group in ("required", "optional") for r in rule["roles"][group]]
    values = {
        name: frame[name].tolist() if name in mapping else [None] * len(frame) for name in names
    }
    rows = [{name: cell(values[name][i]) for name in names} for i in range(len(frame))]
    return ticks, rows, intervals
