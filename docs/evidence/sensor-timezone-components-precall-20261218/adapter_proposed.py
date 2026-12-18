"""Unlinked owned timezone component primitives, not a public string parser.

Data bytes and Source display labels come from frozen trusted resources. Display
filenames are output identity only and are never opened. No host lookup, TZPATH
change, process timezone change or global cache mutation occurs here.
"""

from datetime import timedelta, timezone
from io import BytesIO
from zoneinfo import ZoneInfo


def named(key: str, tzif: bytes):
    """Preserve every declared Source alias key, even if bytes equal another key."""
    if type(key) is not str or type(tzif) is not bytes:
        raise TypeError("Owned timezone primitive requires exact key and bytes")
    return ZoneInfo.from_file(BytesIO(tzif), key=key)


def dateutil_file(tzif: bytes, source_display_filename: str):
    """Proposed Source-shaped provider; future/POSIX equivalence is unqualified."""
    from dateutil.tz import tzfile

    if type(tzif) is not bytes or type(source_display_filename) is not str:
        raise TypeError("Owned dateutil primitive requires bytes and display label")
    return tzfile(BytesIO(tzif), filename=source_display_filename)


def fixed_offset(seconds: int):
    """No free-form grammar is inferred from this exact-second primitive."""
    if type(seconds) is not int:
        raise TypeError("Owned fixed offset requires exact integer seconds")
    return timezone(timedelta(seconds=seconds))


def utc():
    return timezone.utc
