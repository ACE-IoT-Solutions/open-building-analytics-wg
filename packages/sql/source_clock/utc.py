"""Owned transport clocks; no SQL grouping, detector arithmetic, or duration folds."""

import math
import re
from datetime import date
from fractions import Fraction
from numbers import Real

_US = 1_000_000
_EPOCH_ORDINAL = 719163
_RESET = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})"
    r"(?:\.([0-9]{1,6}))?Z"
)
_ECON = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})"
    r"(?:\.([0-9]+))?(?:Z|\+00:00)"
)


class ClockError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _calendar(token, grammar, epoch_ordinal):
    if type(token) is not str or (match := grammar.fullmatch(token)) is None:
        raise ClockError("invalid_timestamp")
    year, month, day, hour, minute, second = (int(v) for v in match.groups()[:6])
    fraction = match[7] or ""
    if any(v != "0" for v in fraction[6:]):
        raise ClockError("timestamp_precision")
    try:
        ordinal = date(year, month, day).toordinal()
    except ValueError as error:
        raise ClockError("invalid_timestamp") from error
    if hour > 23 or minute > 59 or second > 59:
        raise ClockError("invalid_timestamp")
    seconds = (ordinal - epoch_ordinal) * 86400 + hour * 3600 + minute * 60 + second
    return seconds * _US + int(fraction[:6].ljust(6, "0"))


def reset_tick(token):
    # RESET's original ordinal coordinate, not Unix seconds. Differences are exact.
    return _calendar(token, _RESET, 0)


def economizer_tick(token):
    return _calendar(token, _ECON, _EPOCH_ORDINAL)


def economizer_epoch_tick(value):
    """Exact inverse microtick with adjacent-tick ambiguity refusal, not float*1e6."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ClockError("invalid_timestamp")
    try:
        coordinate = float(value)
    except (OverflowError, ValueError) as error:
        raise ClockError("invalid_timestamp") from error
    if not math.isfinite(coordinate):
        raise ClockError("invalid_timestamp")
    numerator, denominator = coordinate.as_integer_ratio()
    whole, remainder = divmod(abs(numerator) * _US, denominator)
    if remainder * 2 > denominator or (remainder * 2 == denominator and whole % 2):
        whole += 1
    tick = -whole if numerator < 0 else whole
    try:
        projected = float(Fraction(tick, _US))
        neighbors = (float(Fraction(tick + delta, _US)) for delta in (-1, 1))
        if projected != coordinate:
            raise ClockError("timestamp_precision")
        if any(neighbor == coordinate for neighbor in neighbors):
            raise ClockError("ambiguous_timestamp")
    except OverflowError as error:
        raise ClockError("invalid_timestamp") from error
    return tick
