"""Decode literal AIRCx run lengths and compare complete results without detector math."""

from copy import deepcopy
from datetime import datetime
import re
import struct

NUMERIC_FIELDS = {"value", "canonicalValue", "nominalSourceValue", "effectiveWireValue"}
UTC_FIXTURE = re.compile(
    r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})"
    r"(?:\.([0-9]+))?(?:Z|\+00:00)\Z"
)


def _original_microticks(row: dict) -> str:
    """Project only a fixture's original UTC coordinate, independently of native clocks."""
    if "epochMicroseconds" in row:
        return row["epochMicroseconds"]
    token = row.get("timestampUtc")
    match = UTC_FIXTURE.fullmatch(token) if isinstance(token, str) else None
    if match is None:
        raise ValueError("AIRCx fixture requires explicit zero-offset UTC text")
    fraction = match[2] or ""
    if any(digit != "0" for digit in fraction[6:]):
        raise ValueError("AIRCx fixture has nonzero submicrosecond evidence")
    stamp = datetime.fromisoformat(match[1])
    delta = stamp - datetime(1970, 1, 1)
    micros = int(fraction[:6].ljust(6, "0"))
    return str((delta.days * 86400 + delta.seconds) * 1_000_000 + micros)


def decode_case(case: dict) -> dict:
    """Expand the frozen observed table; all original scalar values remain untouched."""
    if "rows" in case["input"]:
        return deepcopy(case["input"])
    rows = []
    for block in case["input"]["blocks"]:
        for index in range(block["repeat"]):
            rows.append(
                {
                    "epochMicroseconds": str(
                        int(block["startMicroseconds"]) + index * int(block["stepMicroseconds"])
                    ),
                    "values": deepcopy(block["values"]),
                }
            )
    return {"columns": deepcopy(case["input"]["columns"]), "rows": rows}


def decode_expected(expected: dict, frame: dict) -> dict:
    """Expand hand-authored observations using their original source row clocks."""
    if "encoding" not in expected:
        return deepcopy(expected)
    if expected["encoding"] != "rle-observations":
        raise ValueError("Unknown AIRCx expected encoding")
    envelope = deepcopy(expected["envelope"])
    if "error" in envelope:
        return envelope
    observations = []
    for block in expected["observationBlocks"]:
        for _ in range(block["repeat"]):
            observation = deepcopy(block["value"])
            observation["timestampMicros"] = _original_microticks(frame["rows"][len(observations)])
            observations.append(observation)
    if len(observations) != len(frame["rows"]):
        raise ValueError("AIRCx hand observations do not cover the complete input")
    envelope["observationEligibility"] = observations
    return envelope


def compare(actual: object, expected: object, path: str = "") -> list[str]:
    """Exact members, order, primitive types and binary64 bits; no tolerance or projection."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return [f"{path}: expected object, got {type(actual).__name__}"]
        if set(actual) != set(expected):
            return [f"{path}: object member set differs"]
        return [
            error
            for key, value in expected.items()
            for error in compare(actual[key], value, f"{path}/{key}")
        ]
    if isinstance(expected, list):
        if not isinstance(actual, list):
            return [f"{path}: expected array, got {type(actual).__name__}"]
        if len(actual) != len(expected):
            return [f"{path}: array length {len(actual)} differs from {len(expected)}"]
        return [
            error
            for index, (left, right) in enumerate(zip(actual, expected))
            for error in compare(left, right, f"{path}/{index}")
        ]
    if (
        path.rsplit("/", 1)[-1] in NUMERIC_FIELDS
        and isinstance(expected, (int, float))
        and not isinstance(expected, bool)
    ):
        if not isinstance(actual, (int, float)) or isinstance(actual, bool):
            return [f"{path}: numeric type differs"]
        try:
            if struct.pack(">d", float(actual)) != struct.pack(">d", float(expected)):
                return [f"{path}: binary64 bits differ"]
        except (OverflowError, ValueError):
            return [f"{path}: invalid binary64 number"]
        return []
    if type(actual) is not type(expected) or actual != expected:
        return [f"{path}: primitive value or type differs"]
    return []
