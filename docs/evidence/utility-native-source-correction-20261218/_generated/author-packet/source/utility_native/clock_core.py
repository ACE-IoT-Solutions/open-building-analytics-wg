"""Exact unbounded normalized UTC arithmetic; text/TZ/era codecs remain unowned."""

from fractions import Fraction
from .model import Instant, Month, Obligation


def order_key(clock: Instant | None):
    return (2, Fraction(0)) if clock is None else clock.coordinate()


def same_instant(left: Instant | None, right: Instant | None) -> bool:
    # NULL never equals NULL in the relational join.
    return left is not None and right is not None and left.coordinate() == right.coordinate()


def elapsed(left: Instant | None, right: Instant | None):
    if left is None or right is None:
        return None
    a, b = left.coordinate(), right.coordinate()
    if a[0] == b[0] == 0:
        return b[1] - a[1]
    if a[0] == b[0]:
        return Obligation("clock-arithmetic", "Infinity minus itself has no adopted native outcome")
    return float("inf") if b[0] > a[0] else float("-inf")


def utc_month(clock: Instant | None) -> Month | None:
    if clock is None or clock.kind:
        return None
    ordinal = clock.coordinate()[1] // 86400 + 719163

    def year_start(year: int) -> int:
        previous = year - 1
        return 365 * previous + previous // 4 - previous // 100 + previous // 400 + 1

    # Bracket by doubling, never a fixed year window or machine datetime range.
    if ordinal >= 1:
        lower, upper = 1, 2
        while year_start(upper) <= ordinal:
            lower, upper = upper, upper * 2
    else:
        lower, upper = 0, 1
        while year_start(lower) > ordinal:
            lower, upper = lower * 2 - 1, lower
    while lower + 1 < upper:
        middle = (lower + upper) // 2
        if year_start(middle) <= ordinal:
            lower = middle
        else:
            upper = middle
    year = lower
    remainder = ordinal - year_start(year)
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    for month, length in enumerate((31, 28 + leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31), 1):
        if remainder < length:
            return year, month
        remainder -= length
    raise AssertionError("Internal Gregorian ordinal invariant")
