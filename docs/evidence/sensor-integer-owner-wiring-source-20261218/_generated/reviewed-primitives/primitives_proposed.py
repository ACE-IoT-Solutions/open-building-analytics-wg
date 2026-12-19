"""Unexecuted transport primitive proposal, not connected to native science."""

import json
import re

DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)\Z", re.ASCII)
BASE = 1_000_000_000


def parse_integer(token: str) -> int:
    """Own arbitrary ASCII decimal parsing without changing process policy."""
    if type(token) is not str or DECIMAL.fullmatch(token) is None:
        raise ValueError("Expected an exact JSON integer token")
    negative = token.startswith("-")
    digits = token[1:] if negative else token
    first = len(digits) % 9 or 9
    value = int(digits[:first])
    for start in range(first, len(digits), 9):
        value = value * BASE + int(digits[start : start + 9])
    return -value if negative else value


def integer_text(value: int) -> str:
    """Format only bounded limbs with host decimal conversion, including zero."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("Expected an owned integer")
    # Owned IntegerLexeme subclasses may retain original spelling separately.
    # Bypass any subclass numeric overrides while operating on its stored value.
    value = int.__int__(value)
    negative = value < 0
    if negative:
        value = -value
    limbs = []
    while value >= BASE:
        value, remainder = divmod(value, BASE)
        limbs.append(f"{remainder:09d}")
    return ("-" if negative else "") + str(value) + "".join(reversed(limbs))


def json_text(value, *, sort_keys=False, ensure_ascii=True, allow_nan=True) -> str:
    """Match default JSON spaces/float spelling while owning integer emission.

    This narrow wire renderer accepts string-keyed objects only, matching the
    owned JSON request and safe-fingerprint record. It does not add support for
    arbitrary Python mapping keys, dataframe objects or cyclic host carriers.
    """
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return integer_text(value)
    if isinstance(value, (float, str)):
        return json.dumps(value, ensure_ascii=ensure_ascii, allow_nan=allow_nan)
    if type(value) is list:
        return (
            "["
            + ", ".join(
                json_text(v, sort_keys=sort_keys, ensure_ascii=ensure_ascii, allow_nan=allow_nan)
                for v in value
            )
            + "]"
        )
    if type(value) is dict:
        if any(type(key) is not str for key in value):
            raise TypeError("Owned JSON objects require exact string keys")
        keys = sorted(value) if sort_keys else value
        return (
            "{"
            + ", ".join(
                json.dumps(key, ensure_ascii=ensure_ascii)
                + ": "
                + json_text(
                    value[key], sort_keys=sort_keys, ensure_ascii=ensure_ascii, allow_nan=allow_nan
                )
                for key in keys
            )
            + "}"
        )
    raise TypeError("Unsupported owned JSON value kind")
