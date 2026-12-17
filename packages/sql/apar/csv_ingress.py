"""Literal ASCII-number CSV transport; hardware labels remain exact strings."""

import csv
import io
import re

from .clock import validate_kind
from .values import Number, fail, pointer

DECIMAL = re.compile(r"\A[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
INTEGER = re.compile(r"\A-?(?:0|[1-9][0-9]*)\Z")


def read(source, *, clock_kind="utc"):
    clock_kind = validate_kind(clock_kind)
    if type(source) is bytes:
        try:
            source = source.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            return fail("", "Require UTF-8 CSV bytes", "invalid_input")
    if type(source) is not str:
        return fail("", "Require CSV text or bytes", "invalid_input")
    try:
        records = list(csv.reader(io.StringIO(source, newline=""), strict=True))
    except csv.Error:
        return fail("", "Invalid CSV syntax", "invalid_input")
    if not records:
        fail("/columns", "CSV header is absent", "invalid_input")
    header = records[0]
    if len(set(header)) != len(header) or any(not name for name in header):
        fail("/columns", "Require unique nonempty CSV headers", "invalid_input")
    if "timestamp_utc" not in header:
        fail("/columns/timestamp_utc", "UTC column required", "missing_column")
    columns = {key: [] for key in header if key != "timestamp_utc"}
    times = []
    for record in records[1:]:
        # csv.reader distinguishes a genuinely blank line [] from quoted-empty [''].
        if not record:
            continue
        row = len(times)
        if len(record) != len(header):
            fail(f"/rows/{row}", "CSV row width differs from header", "invalid_input")
        for key, token in zip(header, record, strict=True):
            if key == "timestamp_utc":
                if clock_kind == "numeric":
                    times.append(Number(token) if DECIMAL.fullmatch(token) else token)
                elif clock_kind == "nanoseconds":
                    times.append(int(token) if INTEGER.fullmatch(token) else token)
                else:
                    times.append(token)
            elif key == "equipment_id":
                columns[key].append(token)
            else:
                try:
                    token = token.strip()
                    value = (
                        None
                        if token == ""
                        else Number(token)
                        if DECIMAL.fullmatch(token)
                        else token
                    )
                    columns[key].append(value)
                except ValueError:
                    fail(
                        pointer(f"/rows/{row}", key),
                        "Invalid CSV cell",
                        "invalid_input",
                    )
    return dict(timestamps=times, columns=columns)
