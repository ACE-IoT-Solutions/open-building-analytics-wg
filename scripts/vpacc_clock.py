"""Exact VPACC clock boundary only; no channel math, occupancy or temporal fold.

Pure rational-clock algorithms adapted from approved Python clock.py, SHA256
bb2dfb670aaaaa8a5ef464c1cc3d4b94ef8d21b9132fd6cf23873ec3b29f8932.
No PostgreSQL number, timer, predicate or summary helpers are imported.
"""

from datetime import datetime, timedelta
from fractions import Fraction
import math
import re

UTC_TOKEN = re.compile(
    r"\A([0-9]{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])"
    r"T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9])(?:[.,]([0-9]+))?(?:Z|\+00:00)\Z"
)
EPOCH = datetime(1970, 1, 1)
MICROSECONDS = 1_000_000
MIN_TICK = -62_135_596_800_000_000
MAX_TICK = 253_402_300_799_999_999


class ClockError(ValueError):
    """The complete coordinate cannot be represented in the admitted UTC domain."""


def parse_utc_microseconds(token: object) -> int:
    if not isinstance(token, str) or not (match := UTC_TOKEN.fullmatch(token)):
        raise ClockError("Expected complete extended-calendar ASCII UTC token")
    fraction = match[2] or ""
    if any(digit != "0" for digit in fraction[6:]):
        raise ClockError("Nonzero submicrosecond evidence cannot be truncated")
    try:
        stamp = datetime.fromisoformat(match[1])
    except ValueError as failure:
        raise ClockError("Invalid UTC calendar components") from failure
    delta = stamp - EPOCH
    return (delta.days * 86400 + delta.seconds) * MICROSECONDS + int(fraction[:6].ljust(6, "0"))


def microseconds_from_float(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ClockError("Expected a finite binary64 epoch coordinate")
    try:
        coordinate = float(value)
    except (OverflowError, ValueError) as failure:
        raise ClockError("Epoch coordinate is unrepresentable") from failure
    if not math.isfinite(coordinate):
        raise ClockError("Expected a finite epoch coordinate")
    numerator, denominator = coordinate.as_integer_ratio()
    numerator *= MICROSECONDS
    quotient, remainder = divmod(abs(numerator), denominator)
    if 2 * remainder > denominator or (2 * remainder == denominator and quotient % 2):
        quotient += 1
    tick = -quotient if numerator < 0 else quotient
    if not MIN_TICK <= tick <= MAX_TICK:
        raise ClockError("Coordinate outside UTC years0001..9999")
    if float(Fraction(tick, MICROSECONDS)) != coordinate:
        raise ClockError("Coordinate does not reconstruct an exact source tick")
    if any(float(Fraction(tick + step, MICROSECONDS)) == coordinate for step in (-1, 1)):
        raise ClockError("Adjacent source ticks share this binary64 coordinate")
    return tick


def coordinate_microseconds(value: object) -> int:
    if isinstance(value, str):
        return parse_utc_microseconds(value)
    if isinstance(value, datetime):
        # Timestamp subclasses can retain extra precision absent from datetime.
        # Inspect it before ANY calendar extraction or conversion can discard it.
        if getattr(value, "nanosecond", 0) != 0:
            raise ClockError("Nonzero submicrosecond datetime evidence cannot be truncated")
        if value.tzinfo is None or value.utcoffset() != timedelta(0):
            raise ClockError("Expected an aware UTC datetime")
        # Calendar subtraction preserves exact microseconds without host timezone conversion.
        # Use builtin calendar arithmetic after the precision guard. Subclass
        # subtraction may otherwise impose a narrower nanosecond timedelta range.
        calendar = datetime(
            value.year,
            value.month,
            value.day,
            value.hour,
            value.minute,
            value.second,
            value.microsecond,
        )
        delta = calendar - EPOCH
        return (delta.days * 86400 + delta.seconds) * MICROSECONDS + delta.microseconds
    return microseconds_from_float(value)
