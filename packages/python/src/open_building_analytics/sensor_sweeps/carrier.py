"""Owned plain frame carrier, preserving numeric kinds and original index units."""

import re
import struct

import numpy as np
import pandas as pd

from .contracts import SweepError
from .integers import parse_integer

INTEGER = re.compile(r"-?(?:0|[1-9][0-9]*)\Z")
DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")


def scalar(value):
    if isinstance(value, list):
        raise SweepError("invalid_input", "/", "A scalar cell cannot contain an array")
    if not isinstance(value, dict):
        return value
    kind = value.get("kind")
    if kind == "binary64" and set(value) == {"kind", "bits"}:
        bits = value["bits"]
        if type(bits) is not str or re.fullmatch(r"[0-9a-fA-F]{16}", bits) is None:
            raise SweepError(
                "invalid_input", "/", "Binary64 scalar requires sixteen hexadecimal digits"
            )
        try:
            return struct.unpack(">d", bytes.fromhex(bits))[0]
        except ValueError as error:
            raise SweepError("invalid_input", "/", "Malformed binary64 scalar") from error
    if kind == "integer" and set(value) == {"kind", "decimal"}:
        token = value["decimal"]
        if type(token) is str and INTEGER.fullmatch(token):
            return parse_integer(token)
    if kind == "decimal" and set(value) == {"kind", "lexeme"}:
        token = value["lexeme"]
        if type(token) is str and DECIMAL.fullmatch(token):
            return float(token)
    raise SweepError("invalid_input", "/", "Malformed explicit scalar tag")


def index(spec: dict) -> pd.Index:
    if spec["kind"] == "datetime":
        ticks: list[int] = []
        for item in spec["ticks"]:
            if item is None:
                tick = -(1 << 63)
            elif type(item) is str and INTEGER.fullmatch(item):
                tick = parse_integer(item)
            else:
                raise SweepError(
                    "invalid_timestamp",
                    "/index/ticks",
                    "Datetime ticks require exact decimal integers",
                )
            if not -(1 << 63) <= tick < 1 << 63:
                raise SweepError(
                    "invalid_timestamp", "/index/ticks", "Datetime tick is outside signed64 storage"
                )
            ticks.append(tick)
        unit = spec["unit"]
        if unit not in {"s", "ms", "us", "ns"}:
            raise SweepError(
                "invalid_configuration", "/index/unit", "Unsupported datetime storage unit"
            )
        values = np.asarray(ticks, dtype="int64").view("datetime64[" + unit + "]")
        return pd.DatetimeIndex(values, tz=spec["timezone"])
    if spec["kind"] != "non_datetime" or spec["dtype"] not in {"object", "int64", "float64"}:
        raise SweepError("invalid_configuration", "/index", "Unsupported plain label storage")
    return pd.Index([scalar(value) for value in spec["values"]], dtype=spec["dtype"])


def frame(spec: dict, normalized_limits: dict | None = None) -> pd.DataFrame:
    labels = index(spec["index"])
    columns = {}
    for name, column in spec["columns"].items():
        if column["dtype"] not in {"float64", "object"}:
            raise SweepError(
                "invalid_configuration", "/columns", "Unsupported plain series storage"
            )
        if len(column["values"]) != len(labels):
            raise SweepError("invalid_input", "/columns", "Column length differs from index")
        columns[name] = pd.Series(
            [scalar(value) for value in column["values"]], index=labels, dtype=column["dtype"]
        )
    result = pd.DataFrame(columns, index=labels)
    result.attrs.update(spec["attributes"])
    if normalized_limits is not None:
        result.attrs["sweep_limits"] = normalized_limits
    return result
