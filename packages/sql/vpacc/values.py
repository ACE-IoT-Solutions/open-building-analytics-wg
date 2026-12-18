"""Owned lexical kinds and phase-local finite conversion, without caller coercion."""

import math
from dataclasses import dataclass

# Unicode15.1 White_Space, exactly25 codepoints; no locale or Python C0 extension.
WHITE_SPACE = frozenset(
    chr(i)
    for i in (*range(9, 14), 32, 133, 160, 5760, *range(8192, 8203), 8232, 8233, 8239, 8287, 12288)
)


@dataclass(frozen=True)
class Number:
    token: str


def number(value, *, lexical=False):
    if type(value) in (int, float):
        try:
            result = float(value)
        except OverflowError:
            return None
    elif lexical and type(value) is Number:
        try:
            result = float(value.token)
        except (ValueError, OverflowError):
            return None
    else:
        return None
    return result if math.isfinite(result) else None


def nonblank(value):
    return type(value) is str and any(char not in WHITE_SPACE for char in value)


def plain_object(value):
    return type(value) is dict and all(type(key) is str for key in value)
