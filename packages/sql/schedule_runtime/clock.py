"""Exact adopted UTC Gregorian microticks; no float epochs, time-zone conversion or rounding."""

import datetime as dt
import re
from collections.abc import Callable
from typing import NoReturn

CLOCK = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:[.]([0-9]+))?Z")


def microtick(value, path: str, refuse: Callable[[str, str], NoReturn]) -> int:
    if type(value) is not str:
        return refuse("clock.instant", path)
    match = CLOCK.fullmatch(value)
    if match is None:
        return refuse("clock.instant", path)
    fraction = match[2] or ""
    if any(char != "0" for char in fraction[6:]):
        return refuse("clock.instant", path)
    try:
        stamp = dt.datetime.fromisoformat(match[1]).replace(
            microsecond=int((fraction + "000000")[:6])
        )
    except ValueError:
        return refuse("clock.instant", path)
    delta = stamp - dt.datetime(1970, 1, 1)
    return (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
