"""Load independently frozen VPACC histories and compare the complete native ABI."""

import csv
import hashlib
import json
import math
import re
import struct
from pathlib import Path

NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", re.ASCII)


def cell(text):
    """Preserve missing, Boolean and text kinds without numerical preprocessing."""
    if text == "":
        return None
    if text.lower() in {"true", "false"}:
        return text.lower() == "true"
    if NUMBER.fullmatch(text):
        value = float(text)
        return value if math.isfinite(value) else None
    return text


def decode_case(path: Path):
    """Read original-order clocks and explicit equipment labels, without broadcasting."""
    case = json.loads(path.read_text())
    if "typedInput" in case:
        frame = json.loads((path.parent / case["typedInput"]["path"]).read_text())
    else:
        with (path.parent / "input.csv").open(newline="") as stream:
            reader = csv.DictReader(stream)
            headers, rows = reader.fieldnames, list(reader)
        if headers is None or len(headers) != len(set(headers)):
            raise ValueError("VPACC fixture needs unique column names")
        if any(None in row or any(v is None for v in row.values()) for row in rows):
            raise ValueError("VPACC fixture row shape mismatch")
        frame = {
            "timestamps": [row["timestamp_utc"] for row in rows],
            "equipment_ids": [row["equipment_id"] for row in rows],
            "columns": {
                name: [cell(row[name]) for row in rows]
                for name in headers
                if name not in {"timestamp_utc", "equipment_id"}
            },
        }
    return {
        "ruleId": case["vpaccBinding"]["channel"],
        "frame": frame,
        "params": case.get("params"),
        "vpaccBinding": case["vpaccBinding"],
    }


def rich_expected(root: Path, path: Path):
    """Resolve hand authority by source identity and verify its frozen content hash."""
    ledger = root / "docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json"
    identity = path.relative_to(root).as_posix()
    matches = [item for item in json.loads(ledger.read_text()) if item["sourceCase"] == identity]
    if len(matches) != 1:
        raise ValueError(f"VPACC rich hand authority missing or duplicate: {identity}")
    record = matches[0]
    content = (root / record["richExpected"]).read_bytes()
    if hashlib.sha256(content).hexdigest() != record["richExpectedSha256"]:
        raise ValueError(f"VPACC rich hand authority hash mismatch: {identity}")
    return json.loads(content)


def compare(actual, expected, path=""):
    """Require exact keys/kinds and binary64 values, including signed zero."""
    if isinstance(actual, bool) or isinstance(expected, bool):
        equal = type(actual) is type(expected) and actual == expected
    elif isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        equal = (
            math.isfinite(actual)
            and math.isfinite(expected)
            and struct.pack(">d", float(actual)) == struct.pack(">d", float(expected))
        )
    elif type(actual) is not type(expected):
        equal = False
    elif isinstance(expected, dict):
        if actual.keys() != expected.keys():
            return [f"{path}: object keys differ"]
        return [
            error
            for key in expected
            for error in compare(actual[key], expected[key], f"{path}/{key}")
        ]
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            return [f"{path}: array lengths differ"]
        return [
            error
            for i, (a, e) in enumerate(zip(actual, expected))
            for error in compare(a, e, f"{path}/{i}")
        ]
    else:
        equal = actual == expected
    return [] if equal else [f"{path}: expected {expected!r}, got {actual!r}"]
