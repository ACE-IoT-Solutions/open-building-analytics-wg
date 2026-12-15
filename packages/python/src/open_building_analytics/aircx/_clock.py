"""Exact batch clock boundary for the unregistered educational AIRCx candidate."""

from datetime import date, datetime, time, timedelta, timezone
from importlib.resources import files
import re
from zoneinfo import ZoneInfo

from ._errors import Refusal

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
SECOND = 1_000_000
UTC_TOKEN = re.compile(
    r"([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{2}:[0-9]{2}:[0-9]{2})"
    r"(?:\.([0-9]+))?(Z|\+00:00)\Z"
)
TICK_TOKEN = re.compile(r"(?:0|-?[1-9][0-9]*)\Z")


def pinned_zone(key: str) -> ZoneInfo:
    if (
        not isinstance(key, str)
        or not key
        or any(part in {"", ".", ".."} for part in key.split("/"))
    ):
        raise ValueError("Invalid timezone key")
    with files("tzdata.zoneinfo").joinpath(*key.split("/")).open("rb") as stream:
        return ZoneInfo.from_file(stream, key=key)


def tick_of(stamp: datetime) -> int:
    delta = stamp.astimezone(timezone.utc) - EPOCH
    return (delta.days * 86400 + delta.seconds) * SECOND + delta.microseconds


def instant(tick: int, zone: ZoneInfo, path: str) -> datetime:
    try:
        return (EPOCH + timedelta(microseconds=tick)).astimezone(zone)
    except (OverflowError, ValueError) as error:
        raise Refusal("unsupported_clock", path) from error


def parse_row_clock(row: dict, zone: ZoneInfo, path: str) -> tuple[int, datetime]:
    if "epochMicroseconds" in row:
        token = row["epochMicroseconds"]
        if not isinstance(token, str) or not TICK_TOKEN.fullmatch(token):
            raise Refusal("invalid_timestamp", path)
        try:
            tick = int(token)
        except ValueError as error:
            raise Refusal("unsupported_clock", path) from error
    else:
        token = row.get("timestampUtc")
        match = UTC_TOKEN.fullmatch(token) if isinstance(token, str) else None
        if match is None:
            raise Refusal("invalid_timestamp", path)
        fraction = match[3] or ""
        if any(char != "0" for char in fraction[6:]):
            raise Refusal("invalid_timestamp", path)
        try:
            stamp = datetime.fromisoformat(f"{match[1]}T{match[2]}+00:00")
        except ValueError as error:
            raise Refusal("invalid_timestamp", path) from error
        tick = tick_of(stamp) + int(fraction[:6].ljust(6, "0"))
    return tick, instant(tick, zone, path)


def midnight(day: date, zone: ZoneInfo, path: str) -> int:
    """Require a unique round-tripping local midnight only when its bounds are needed."""
    naive = datetime.combine(day, time())
    candidates = set()
    for fold in (0, 1):
        try:
            aware = naive.replace(tzinfo=zone, fold=fold)
            utc = aware.astimezone(timezone.utc)
            if utc.astimezone(zone).replace(tzinfo=None) == naive:
                candidates.add(tick_of(utc))
        except (OverflowError, ValueError):
            pass
    if len(candidates) != 1:
        raise Refusal("unsupported_clock", path)
    return candidates.pop()


def day_bounds(day: date, zone: ZoneInfo, path: str) -> tuple[int, int]:
    try:
        following = day + timedelta(days=1)
    except OverflowError as error:
        raise Refusal("unsupported_clock", path) from error
    return midnight(day, zone, path), midnight(following, zone, path)


def elapsed_compare(ticks: int, seconds: float, operator: str = ">=") -> bool:
    numerator, denominator = seconds.as_integer_ratio()
    left, right = ticks * denominator, numerator * SECOND
    return {">=": left >= right, ">": left > right, "<": left < right}[operator]
