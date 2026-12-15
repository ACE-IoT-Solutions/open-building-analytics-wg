"""Strict JSON evidence comparisons with explicit binary64 counter projection."""

from __future__ import annotations

import math
import struct
from typing import Any

COUNTERS = {"activeSeconds", "coveredSeconds", "faultSeconds"}


def bits(value: int | float) -> bytes | None:
    try:
        value = float(value)
    except OverflowError:
        return None
    return struct.pack(">d", value) if math.isfinite(value) else None


def exact(actual: Any, expected: Any) -> bool:
    """Metadata preserves JSON scalar types, key sets, order and finite F64 bits."""
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, float):
        encoded = bits(expected)
        return encoded is not None and bits(actual) == encoded
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            exact(actual[key], value) for key, value in expected.items()
        )
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(
            exact(a, e) for a, e in zip(actual, expected, strict=True)
        )
    return actual == expected


def output_field(actual: Any, expected: Any, field: str) -> bool:
    """Expected integer duration literals project once into the API's F64 domain."""
    if field != "summary":
        return exact(actual, expected)
    if not isinstance(actual, dict) or not isinstance(expected, dict):
        return False
    if actual.keys() != expected.keys():
        return False
    for key, value in expected.items():
        observed = actual[key]
        if key in COUNTERS:
            if type(value) not in (int, float) or type(observed) not in (int, float):
                return False
            encoded = bits(value)
            if encoded is None or bits(observed) != encoded:
                return False
        elif not exact(observed, value):
            return False
    return True
