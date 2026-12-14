"""CSV, finite-value and parameter transport; contains no diagnostic arithmetic."""

import csv
from datetime import datetime, timezone
import json
import math
import re
from numbers import Real
from pathlib import Path

IDS = {"g36.mzvav.fc01", "g36.mzvav.fc04", "oba.sensor.flatline"}


class InputError(ValueError):
    def __init__(self, code, path, message):
        self.record = {"code": code, "path": path, "message": message}
        super().__init__(message)


def read_json(path):
    try:
        return json.loads(
            Path(path).read_text(),
            parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)),
        )
    except (OSError, ValueError) as error:
        raise InputError("invalid_json", "/", "Expected readable finite JSON") from error


def cards(root):
    from packages.cdl.admission import catalog

    return {
        identifier: record[0] for identifier, record in catalog(root).items() if identifier in IDS
    }


def params(card, overrides):
    if not isinstance(overrides, dict):
        raise InputError("invalid_shape", "/params", "Expected an object")
    declarations = {p["name"]: p for p in card["parameters"]}
    unknown = sorted(set(overrides) - set(declarations))
    if unknown:
        raise InputError(
            "unknown_parameter",
            "/params/" + unknown[0],
            "Parameter is not declared by this card",
        )
    result = {name: p["default"] for name, p in declarations.items()}
    result.update(overrides)
    for name in sorted(result):
        value = result[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or finite(value) is None:
            raise InputError(
                "invalid_parameter", "/params/" + name, "Expected finite numeric value"
            )
        declaration = declarations[name]
        if value < declaration["min"] or value > declaration["max"]:
            raise InputError(
                "parameter_out_of_bounds",
                "/params/" + name,
                "Value exceeds card bounds",
            )
    return result


def finite(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (TypeError, ValueError, OverflowError):
        return None


CSV_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", re.ASCII)


def csv_number(token):
    if not isinstance(token, str) or not CSV_NUMBER.fullmatch(token.strip()):
        return None
    try:
        return finite(float(token))
    except (ValueError, OverflowError):
        return None


def csv_frames(path, card):
    required = ["timestamp_utc"] + [r["name"] for r in card["roles"]["required"]]
    try:
        stream = Path(path).open(newline="")
    except OSError as error:
        raise InputError("invalid_input", "/", "Expected readable CSV") from error
    with stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames or []
        if len(columns) != len(set(columns)):
            raise InputError("invalid_shape", "/columns", "Duplicate columns are not allowed")
        for column in required:
            if column not in columns:
                raise InputError(
                    "missing_column", "/columns/" + column, "Required column is absent"
                )
        unknown = sorted(set(columns) - set(required))
        if unknown:
            raise InputError(
                "unknown_column",
                "/columns/" + unknown[0],
                "Column is not declared by this rule",
            )
        frames = []
        for index, row in enumerate(reader):
            if None in row or any(v is None for v in row.values()):
                raise InputError(
                    "invalid_shape",
                    f"/rows/{index}",
                    "CSV row has incorrect field count",
                )
            try:
                match = re.fullmatch(
                    r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?(Z|\+00:00)",
                    row["timestamp_utc"],
                    re.ASCII,
                )
                if not match:
                    raise ValueError(
                        "Expected UTC ISO timestamp with at most nine fractional digits"
                    )
                timestamp = datetime.fromisoformat(match[1] + "+00:00")
                offset = timestamp.utcoffset()
                if offset is None or offset.total_seconds() != 0:
                    raise ValueError("UTC required")
                seconds = timestamp.astimezone(timezone.utc).timestamp()
                if match[2]:
                    seconds += int(match[2]) / 10 ** len(match[2])
                if not math.isfinite(seconds) or frames and seconds <= frames[-1]["timestamp"]:
                    raise ValueError("timestamps must strictly increase")
            except (ValueError, OverflowError) as error:
                raise InputError(
                    "invalid_timestamp",
                    f"/rows/{index}/timestamp_utc",
                    "Expected strictly increasing UTC timestamps",
                ) from error
            frames.append(
                {
                    "timestamp": seconds,
                    "roles": {role: csv_number(row[role]) for role in required[1:]},
                }
            )
    return frames


def case(card, case_id, frames, overrides, expected=None, tolerance=0):
    value = {
        "ruleId": card["id"],
        "caseId": case_id,
        "source": "validated-csv",
        "card": {
            "id": card["id"],
            "roles": card["roles"],
            "parameters": card["parameters"],
        },
        "frames": frames,
        "params": params(card, overrides),
        "tolerance": tolerance,
    }
    if expected is not None:
        value["expected"] = expected
    return value
