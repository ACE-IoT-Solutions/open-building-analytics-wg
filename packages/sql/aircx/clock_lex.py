"""Clock token DATA only; native SQL validates dates, offsets and increasing time."""

import re

TICK = re.compile(r"(?:0|-?[1-9][0-9]*)\Z", re.ASCII)
UTC = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})"
    r"(?:\.([0-9]+))?(Z|\+00:00)\Z",
    re.ASCII,
)
# Normative Gregorian0001..9999 UTC range, in exact integral microseconds.
MINIMUM = -62135596800000000
MAXIMUM = 253402300799999999


def fields(row):
    """Do not raise early: a prior row may have a native calendar/order error."""
    empty: dict[str, object] = dict(
        kind="invalid",
        epoch=None,
        year=None,
        month=None,
        day=None,
        hour=None,
        minute=None,
        second=None,
        microsecond=None,
        error="invalid_timestamp",
    )
    if "epochMicroseconds" in row:
        token = row["epochMicroseconds"]
        if type(token) is not str or TICK.fullmatch(token) is None:
            return empty
        if len(token) > 20:
            return dict(empty, error="unsupported_clock")
        integer = int(token)
        if not MINIMUM <= integer <= MAXIMUM:
            return dict(empty, error="unsupported_clock")
        return dict(empty, kind="epoch", epoch=integer, error=None)
    token = row.get("timestampUtc")
    match = UTC.fullmatch(token) if type(token) is str else None
    if match is None:
        return empty
    fraction = match[7] or ""
    if any(char != "0" for char in fraction[6:]):
        return empty
    year, month, day, hour, minute, second = (int(match[i]) for i in range(1, 7))
    if not (
        1 <= year <= 9999
        and 1 <= month <= 12
        and 1 <= day <= 31
        and 0 <= hour <= 23
        and 0 <= minute <= 59
        and 0 <= second <= 59
    ):
        return empty
    return dict(
        kind="utc",
        epoch=None,
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        second=second,
        microsecond=int(fraction[:6].ljust(6, "0")),
        error=None,
    )
