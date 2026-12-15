"""Explicit VPACC fixture decoding and typed table shape; never evaluates a rule."""

import csv
import json
import math
from pathlib import Path

from scripts.vpacc_clock import ClockError, parse_utc_microseconds


def input_filename(case):
    return case.get("typedInput", {}).get("path", "input.csv")


def typed_rows(table, columns):
    if not isinstance(table, dict) or set(table) != {"timestamps", "columns", "equipment_ids"}:
        raise ValueError("Typed fixture requires timestamps, columns and equipment_ids")
    times, cells, labels = table["timestamps"], table["columns"], table["equipment_ids"]
    if not isinstance(times, list) or not isinstance(cells, dict) or set(cells) != set(columns):
        raise ValueError("Typed fixture canonical column inventory differs")
    if not isinstance(labels, list) or len(labels) != len(times):
        raise ValueError("Typed fixture equipment labels must align with timestamps")
    if any(not isinstance(label, str) or not label for label in labels):
        raise ValueError("Typed fixture equipment labels must be exact nonempty strings")
    if any(not isinstance(values, list) or len(values) != len(times) for values in cells.values()):
        raise ValueError("Typed fixture columns must align with timestamps")
    for token in times:
        try:
            parse_utc_microseconds(token)
        except ClockError as failure:
            raise ValueError("Typed fixture timestamp grammar is invalid") from failure
    for values in cells.values():
        for value in values:
            if type(value) is float and not math.isfinite(value):
                raise ValueError("Typed JSON fixture cannot encode nonfinite numbers")
            if value is not None and type(value) not in (bool, str, int, float):
                raise ValueError("Typed fixture cells must be scalar JSON values or null")
    rows = [
        {"timestamp_utc": token, "equipment_id": labels[i], **{k: v[i] for k, v in cells.items()}}
        for i, token in enumerate(times)
    ]
    return ["timestamp_utc", "equipment_id", *columns], rows


def load_fixture(case_path: Path):
    case = json.loads(case_path.read_text())
    declared = case.get("typedInput")
    if declared is None:
        with (case_path.parent / "input.csv").open() as stream:
            reader = csv.DictReader(stream)
            return reader.fieldnames or [], list(reader)
    if declared != {"format": "vpacc-typed-rows-v1", "path": "input.typed.json"}:
        raise ValueError("Unknown explicit VPACC typed input discriminator")
    if "vpaccBinding" not in case:
        raise ValueError("Typed VPACC fixture requires VPACC binding")
    columns = [role["column"] for role in case["vpaccBinding"]["roles"].values()]
    table = json.loads((case_path.parent / declared["path"]).read_text())
    return typed_rows(table, columns)
