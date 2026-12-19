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
    days = clock.coordinate()[1] // 86400
    # Gregorian400-year decomposition; floor division works before the epoch too.
    shifted = days + 719468
    era, day_of_era = divmod(shifted, 146097)
    year_of_era = (
        day_of_era - day_of_era // 1460 + day_of_era // 36524 - day_of_era // 146096
    ) // 365
    year = year_of_era + era * 400
    day_of_year = day_of_era - (365 * year_of_era + year_of_era // 4 - year_of_era // 100)
    month_prime = (5 * day_of_year + 2) // 153
    month = month_prime + 3 if month_prime < 10 else month_prime - 9
    return year + (month <= 2), month
