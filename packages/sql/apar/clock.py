"""APAR clock transport, preserving raw binary64 and original nanosecond links."""

import re
from typing import NoReturn

from .values import Number, fail, numeric

UTC = re.compile(
    r"\A([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})"
    r"(?:\.([0-9]{1,9}))?(?:Z|\+00:00)\Z"
)
SIGNED_INTEGER = re.compile(r"\A-?(?:0|[1-9][0-9]*)\Z")


def validate_kind(value: object) -> str:
    if type(value) is not str or value not in ("numeric", "utc", "nanoseconds"):
        return fail("/clock", "Unknown APAR clock adapter")
    return value


def invalid(row: int, message: str) -> NoReturn:
    return fail(f"/rows/{row}/timestamp", message, "invalid_timestamp")


def utc_tick(value, row) -> int:
    """Explicit SQL UTC adapter: Gregorian0001--9999, independent of raw seconds."""
    match = UTC.fullmatch(value) if type(value) is str else None
    if match is None:
        return invalid(
            row,
            "Require ASCII UTC text with T, Z or +00:00 and at most9 fractional digits",
        )
    year, month, day, hour, minute, second = (int(v) for v in match.groups()[:6])
    if year < 1:
        return invalid(row, "UTC text requires Gregorian years0001--9999")
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    month_days = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if not 1 <= month <= 12 or not 1 <= day <= month_days[month - 1]:
        return invalid(row, "Invalid Gregorian date")
    if hour > 23 or minute > 59 or second > 59:
        return invalid(row, "Invalid UTC time of day")
    # Count Gregorian leap boundaries preceding this year, including year zero.
    days_before_year = 365 * year + (year + 3) // 4 - (year + 99) // 100 + (year + 399) // 400
    epoch_days = 365 * 1970 + (1970 + 3) // 4 - (1970 + 99) // 100 + (1970 + 399) // 400
    days = days_before_year + sum(month_days[: month - 1]) + day - 1 - epoch_days
    whole_seconds = days * 86400 + hour * 3600 + minute * 60 + second
    fraction = int((match.group(7) or "").ljust(9, "0"))
    return whole_seconds * 1_000_000_000 + fraction


def admit(values, *, kind="numeric", lexical=False) -> list[float]:
    """Project only an explicitly selected clock domain, without sorting rows."""
    kind = validate_kind(kind)
    result = []
    before_tick = None
    for row, original in enumerate(values):
        tick = None
        if kind == "numeric":
            now = numeric(original, lexical=lexical)
        else:
            if (
                kind == "nanoseconds"
                and lexical
                and type(original) is Number
                and type(original.lexeme) is str
                and SIGNED_INTEGER.fullmatch(original.lexeme)
            ):
                original = int(original.lexeme)
            if kind == "utc":
                tick = utc_tick(original, row)
            elif type(original) is int and -(2**127) <= original < 2**127:
                tick = original
            else:
                return invalid(row, "Require exact signed128 nanosecond integer")
            whole = abs(tick) // 1_000_000_000
            if tick < 0:
                whole = -whole
            remainder = tick - whole * 1_000_000_000
            now = float(whole) + float(remainder) / 1_000_000_000
            if before_tick is not None:
                exact_delta = tick - before_tick
                if exact_delta <= 0 or (exact_delta == 60_000_000_000) != (now - result[-1] == 60):
                    return invalid(row, "Projection must preserve original order and exact60 links")
            before_tick = tick
        if now is None or (result and now <= result[-1]):
            return invalid(row, "Require finite strictly increasing UTC seconds")
        result.append(now)
    return result
