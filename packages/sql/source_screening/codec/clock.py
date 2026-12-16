"""UTC microsecond codec and exact temporal primitives; no rule/streak state machine."""

from datetime import datetime
from fractions import Fraction
import re
from collections.abc import Sequence
from .errors import CodecError
from .literals import SqlLiteral, finite_number
from .numeric import PgNumeric

UTC_TOKEN = re.compile(
    r"\A([0-9]{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])"
    r"T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9])(?:\.([0-9]+))?(?:Z|\+00:00)\Z"
)
EPOCH = datetime(1970, 1, 1)
MICROSECONDS = 1000000
HOUR = 3600 * MICROSECONDS


def _tick(value: object) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise CodecError("invalid_tick", "Expected an exact integer microsecond tick")
    return value


def parse_utc_microseconds(token: object) -> int:
    if not isinstance(token, str) or not (match := UTC_TOKEN.fullmatch(token)):
        raise CodecError("invalid_timestamp", "Expected a complete explicit UTC ISO token")
    fraction = match[2] or ""
    if any(digit != "0" for digit in fraction[6:]):
        raise CodecError(
            "timestamp_precision", "Nonzero submicrosecond evidence cannot be truncated"
        )
    try:
        stamp = datetime.fromisoformat(match[1])
    except ValueError as failure:
        raise CodecError("invalid_timestamp", "Invalid UTC calendar components") from failure
    delta = stamp - EPOCH
    return (delta.days * 86400 + delta.seconds) * MICROSECONDS + int(fraction[:6].ljust(6, "0"))


def ratio_to_float(numerator: int, denominator: int) -> float:
    numerator, denominator = _tick(numerator), _tick(denominator)
    if denominator == 0:
        raise CodecError("division_by_zero", "Exact ratio has a zero denominator")
    try:
        # Fraction.__float__ performs one correctly-rounded integer true division;
        # casting either operand first introduces an observable second rounding.
        return float(Fraction(numerator, denominator))
    except OverflowError as failure:
        raise CodecError(
            "float_overflow", "Exact ratio cannot be projected to finite binary64"
        ) from failure


def seconds_from_microseconds(ticks: int) -> float:
    return ratio_to_float(ticks, MICROSECONDS)


def microseconds_from_float(coordinate: object) -> int:
    value = finite_number(coordinate)
    numerator, denominator = value.as_integer_ratio()
    numerator *= MICROSECONDS
    quotient, remainder = divmod(abs(numerator), denominator)
    if 2 * remainder > denominator or (2 * remainder == denominator and quotient % 2):
        quotient += 1
    candidate = -quotient if numerator < 0 else quotient
    if seconds_from_microseconds(candidate) != value:
        raise CodecError(
            "timestamp_precision", "Coordinate does not reconstruct an exact source tick"
        )
    if any(seconds_from_microseconds(candidate + step) == value for step in (-1, 1)):
        raise CodecError(
            "ambiguous_timestamp", "Adjacent source ticks share this binary64 coordinate"
        )
    return candidate


def forward_intervals(
    ticks: Sequence[int], max_gap_microseconds: int = HOUR
) -> list[tuple[int, bool]]:
    """The fixed profile's clock intervals only; no raw/confirmed/mode masks are applied."""
    maximum = _tick(max_gap_microseconds)
    if maximum <= 0:
        raise CodecError("invalid_gap", "Clock gap bound must be positive")
    for index, value in enumerate(ticks):
        _tick(value)
        if index and value <= ticks[index - 1]:
            raise CodecError(
                "invalid_timestamp", "Original timestamps must strictly increase", f"/rows/{index}"
            )
    result = []
    for first, second in zip(ticks, ticks[1:]):
        duration = second - first
        result.append((0, True) if duration > maximum else (duration, False))
    if ticks:
        result.append((0, False))
    return result


def hour_bucket(tick: int) -> int:
    return (_tick(tick) // HOUR) * HOUR


def confirmation_reached(total_microseconds: int, seconds_literal: SqlLiteral | PgNumeric) -> bool:
    """Compare an already accumulated exact total with the actual rendered decimal threshold."""
    ticks = _tick(total_microseconds)
    if ticks < 0:
        raise CodecError("invalid_tick_total", "Held totals must be nonnegative")
    threshold = (
        seconds_literal.numeric if isinstance(seconds_literal, SqlLiteral) else seconds_literal
    )
    return ticks * 10**threshold.scale >= threshold.coefficient * MICROSECONDS
