"""Independent literal CSV transport and strict source-result comparison; no FDD math."""

import csv
import json
import math
from pathlib import Path
import re
import struct
from typing import Any

PROFILE = "openfdd-economizer-postgres-16b34032-v1"
DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", re.ASCII)


def number(token: str) -> float | None:
    token = token.strip()
    if not DECIMAL.fullmatch(token):
        return None
    value = float(token)
    return value if math.isfinite(value) else None


def read_frame(path: Path, *, identities: bool) -> dict:
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle)
        headers, rows = reader.fieldnames, list(reader)
    if not headers or len(headers) != len(set(headers)) or "timestamp_utc" not in headers:
        raise ValueError(f"Invalid exact economizer CSV header: {path}")
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError(f"Invalid exact economizer CSV row shape: {path}")
    result = {
        "timestamps": [row["timestamp_utc"] for row in rows],
        "columns": {
            key: [number(row[key]) for row in rows]
            for key in headers
            if key not in {"timestamp_utc", "equipment_id"}
        },
    }
    if identities and "equipment_id" in headers:
        result["equipment_ids"] = [row["equipment_id"] for row in rows]
    return result


def decode_case(path: Path, rule_id: str) -> dict:
    case = json.loads(path.read_text())
    if case.get("profileId") != PROFILE:
        raise ValueError("Fixture has the wrong economizer profile")
    params = dict(case.get("params", {}))
    if case.get("pollSeconds") is not None:
        if "pollSeconds" in params and params["pollSeconds"] != case["pollSeconds"]:
            raise ValueError("Conflicting fixture pollSeconds")
        params["pollSeconds"] = case["pollSeconds"]
    result = {
        "ruleId": rule_id,
        "frame": read_frame(path.with_name("input.csv"), identities=True),
        "params": params,
        "economizerBinding": case["economizerBinding"],
    }
    weather = path.with_name("weather.csv")
    if weather.exists():
        result["weather"] = read_frame(weather, identities=False)
    return result


def pandas_frame(value: dict) -> Any:
    """Preserve original tokens and labels; pandas never parses the clock."""
    import pandas as pd

    frame = pd.DataFrame(value["columns"], index=pd.Index(value["timestamps"], dtype=object))
    if "equipment_ids" in value:
        frame["equipment_id"] = value["equipment_ids"]
    return frame


def compare(actual: object, expected: object, path: str = "") -> list[str]:
    """All five success fields are exact; batch errors retain code/state without arrays."""
    if isinstance(expected, dict) and "error" in expected:
        if not set(expected).issubset({"profileId", "error"}) or (
            "profileId" in expected and expected["profileId"] != PROFILE
        ):
            return [f"{path}: invalid refused-fixture identity metadata"]
        if not isinstance(actual, dict) or set(actual) != {"error"}:
            return [f"{path}: expected only a whole-batch error envelope"]
        error = actual["error"]
        wanted = expected["error"]
        if not isinstance(error, dict) or not isinstance(wanted, dict):
            return [f"{path}/error: invalid error shape"]
        return compare({key: error.get(key) for key in wanted}, wanted, path + "/error")
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            return [f"{path}: exact object key set differs"]
        return [
            message
            for key, value in expected.items()
            for message in compare(actual[key], value, path + "/" + key)
        ]
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            return [f"{path}: array type or length differs"]
        return [
            message
            for i, value in enumerate(expected)
            for message in compare(actual[i], value, path + "/" + str(i))
        ]
    if expected is None or type(expected) in (str, bool):
        return (
            []
            if type(actual) is type(expected) and actual == expected
            else [f"{path}: type/value differs"]
        )
    if (
        isinstance(expected, (int, float))
        and isinstance(actual, (int, float))
        and not isinstance(actual, bool)
    ):
        try:
            if math.isfinite(float(actual)) and struct.pack(">d", float(actual)) == struct.pack(
                ">d", float(expected)
            ):
                return []
        except (OverflowError, ValueError):
            pass
    return [f"{path}: exact binary64 value differs"]
