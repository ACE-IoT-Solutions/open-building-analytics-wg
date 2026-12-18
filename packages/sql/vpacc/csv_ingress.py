"""Explicit fixture-compatible CSV grammar; quoting never establishes a typed cell."""

import csv
import io
import re

from .errors import Refusal, pointer
from .values import Number

DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", re.ASCII)


def _cell(text):
    if text == "":
        return None
    if text == "true":
        return True
    if text == "false":
        return False
    if DECIMAL.fullmatch(text):
        return Number(text)
    return text


def decode(value, definition):
    try:
        if type(value) is bytes:
            text = value.decode("utf-8", errors="strict")
        elif type(value) is str:
            value.encode("utf-8", errors="strict")
            text = value
        else:
            raise ValueError("Plain CSV text required")
        records = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except (ValueError, UnicodeError, csv.Error) as error:
        raise Refusal("invalid_configuration", "/frame") from error
    if not records:
        raise Refusal("missing_column", "/frame/columns")
    headers, rows = records[0], [row for row in records[1:] if row]
    if len(headers) != len(set(headers)):
        raise Refusal("missing_column", "/frame/columns")
    for column in definition["roles"].values():
        if column not in headers:
            raise Refusal("missing_column", pointer("/frame/columns", column))
    for name, target in (("timestamp_utc", "timestamps"), ("equipment_id", "equipment_ids")):
        if name not in headers:
            raise Refusal("missing_column", "/frame/" + target)
    if any(len(row) != len(headers) for row in rows):
        raise Refusal("invalid_configuration", "/frame")
    indices = {name: i for i, name in enumerate(headers)}
    return {
        "timestamps": [row[indices["timestamp_utc"]] for row in rows],
        "equipment_ids": [row[indices["equipment_id"]] for row in rows],
        "columns": {
            name: [_cell(row[i]) for row in rows]
            for name, i in indices.items()
            if name not in ("timestamp_utc", "equipment_id")
        },
    }
