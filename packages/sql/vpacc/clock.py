"""Exact VPACC transport clock; no occupancy, channel or accumulator equations.

Same-language rational boundary follows the explicitly approved VPACC primitive;
calendar parsing is owned Gregorian integer arithmetic, with no host timezone.
"""

import re
from fractions import Fraction

from .errors import Refusal
from .values import number

TOKEN = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})"
    r"(?:[.,]([0-9]+))?(?:Z|\+00:00)",
    re.ASCII,
)
MICRO = 1_000_000
GRID = 60_000_000
MIN_TICK = -62_135_596_800_000_000
MAX_TICK = 253_402_300_799_999_999
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def _leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def _ordinal(year, month, day):
    prior = year - 1
    return (
        365 * prior
        + prior // 4
        - prior // 100
        + prior // 400
        + sum(MONTH_DAYS[: month - 1])
        + (_leap(year) and month > 2)
        + day
        - 1
    )


EPOCH_ORDINAL = 719162


def utc_tick(value):
    match = TOKEN.fullmatch(value)
    if match is None:
        raise ValueError("Full-subject UTC token required")
    year, month, day, hour, minute, second = (int(match[i]) for i in range(1, 7))
    if not 1 <= year <= 9999 or not 1 <= month <= 12:
        raise ValueError("Calendar range")
    maximum = MONTH_DAYS[month - 1] + (month == 2 and _leap(year))
    if not 1 <= day <= maximum or hour > 23 or minute > 59 or second > 59:
        raise ValueError("Calendar components")
    fraction = match[7] or ""
    if any(char != "0" for char in fraction[6:]):
        raise ValueError("Nonzero submicrosecond digits")
    micros = int(fraction[:6].ljust(6, "0"))
    days = _ordinal(year, month, day) - EPOCH_ORDINAL
    return (days * 86400 + hour * 3600 + minute * 60 + second) * MICRO + micros


def float_tick(value, *, lexical=False):
    coordinate = number(value, lexical=lexical)
    if coordinate is None:
        raise ValueError("Finite binary64 coordinate required")
    numerator, denominator = coordinate.as_integer_ratio()
    numerator *= MICRO
    quotient, remainder = divmod(abs(numerator), denominator)
    if remainder * 2 > denominator or (remainder * 2 == denominator and quotient % 2):
        quotient += 1
    tick = -quotient if numerator < 0 else quotient
    if not MIN_TICK <= tick <= MAX_TICK:
        raise ValueError("Calendar range")
    if float(Fraction(tick, MICRO)) != coordinate:
        raise ValueError("Coordinate does not reconstruct")
    if any(float(Fraction(tick + step, MICRO)) == coordinate for step in (-1, 1)):
        raise ValueError("Adjacent tick ambiguity")
    return tick


def admit(values, *, lexical=False):
    result = []
    for i, value in enumerate(values):
        try:
            tick = utc_tick(value) if type(value) is str else float_tick(value, lexical=lexical)
            if result and (tick <= result[-1] or (tick - result[0]) % GRID):
                raise ValueError("Original order or anchored grid")
        except ValueError as error:
            raise Refusal("invalid_timestamp", "/frame/timestamps/" + str(i)) from error
        result.append(tick)
    return result
