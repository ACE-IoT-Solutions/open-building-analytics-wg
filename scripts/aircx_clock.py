"""NONLIVE C6 clock admission/representation checks; no detector or window evaluator."""

from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from importlib.resources import files
import tzdata
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
MIN_TICK = -62135596800000000
MAX_TICK = 253402300799999999
_INTEGER = re.compile(r"-?(?:0|[1-9][0-9]*)", re.ASCII)
_UTC = re.compile(
    r"([0-9]{4})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T"
    r"([01][0-9]|2[0-3]):([0-5][0-9]):([0-5][0-9])"
    r"(?:\.([0-9]{1,6}0*))?(?:Z|\+00:00)",
    re.ASCII,
)


class ContractError(ValueError):
    def __init__(self, code, path, message):
        self.code, self.path = code, path
        super().__init__(message)


def segment(value):
    return str(value).replace("~", "~0").replace("/", "~1")


def utc_from_tick(tick, path):
    if not MIN_TICK <= tick <= MAX_TICK:
        raise ContractError("unsupported_clock", path, "clock outside Gregorian0001..9999")
    return EPOCH + timedelta(microseconds=tick)


def tick_from_utc(value):
    delta = value - EPOCH
    return ((delta.days * 86400 + delta.seconds) * 1_000_000) + delta.microseconds


def parse_clock(row, path="/input/rows/0/timestamp"):
    if not isinstance(row, dict):
        raise ContractError("invalid_timestamp", path, "original clock object required")
    keys = {"timestampUtc", "epochMicroseconds"} & row.keys()
    if len(keys) != 1:
        raise ContractError("invalid_timestamp", path, "exactly one original clock required")
    if "epochMicroseconds" in keys:
        token = row["epochMicroseconds"]
        if not isinstance(token, str) or token == "-0" or _INTEGER.fullmatch(token) is None:
            raise ContractError("invalid_timestamp", path, "canonical integer microtick required")
        if len(token.removeprefix("-")) > 18:
            raise ContractError("unsupported_clock", path, "clock outside Gregorian0001..9999")
        tick = int(token)
        utc_from_tick(tick, path)
        return tick
    token = row["timestampUtc"]
    match = _UTC.fullmatch(token) if isinstance(token, str) else None
    if match is None:
        raise ContractError("invalid_timestamp", path, "exact ASCII UTC microsecond token required")
    fields = [int(value) for value in match.groups()[:6]]
    fraction = (match.group(7) or "").ljust(6, "0")[:6]
    try:
        year, month, day, hour, minute, second = fields
        instant = datetime(
            year,
            month,
            day,
            hour,
            minute,
            second,
            microsecond=int(fraction),
            tzinfo=UTC,
        )
    except ValueError as error:
        raise ContractError("invalid_timestamp", path, "invalid Gregorian clock") from error
    return tick_from_utc(instant)


def load_zone(name, *, pinned_directory=None):
    if not isinstance(name, str) or any(part in ("", ".", "..") for part in name.split("/")):
        raise ContractError(
            "invalid_configuration",
            "/binding/reportingTimezone",
            "normalized IANA key required",
        )
    try:
        if pinned_directory is not None and name != "UTC":
            with (Path(pinned_directory) / name).open("rb") as stream:
                return ZoneInfo.from_file(stream, key=name)
        if tzdata.IANA_VERSION != "2025b":
            raise ValueError("C6 metadata requires pinned IANA2025b")
        with files("tzdata.zoneinfo").joinpath(*name.split("/")).open("rb") as stream:
            return ZoneInfo.from_file(stream, key=name)
    except (OSError, ValueError, ZoneInfoNotFoundError) as error:
        raise ContractError(
            "invalid_configuration", "/binding/reportingTimezone", "unknown IANA zone"
        ) from error


def unique_midnight(day: date, zone, path):
    local = datetime.combine(day, time.min)
    ticks = set()
    for fold in (0, 1):
        try:
            utc = local.replace(tzinfo=zone, fold=fold).astimezone(UTC)
            back = utc.astimezone(zone).replace(tzinfo=None)
        except (OverflowError, ValueError) as error:
            raise ContractError(
                "unsupported_clock", path, "midnight outside calendar domain"
            ) from error
        if back == local:
            ticks.add(tick_from_utc(utc))
    if len(ticks) != 1:
        raise ContractError(
            "unsupported_clock", path, "required midnight has no unique UTC mapping"
        )
    return next(iter(ticks))


def calendar_context(tick, zone, *, require_bounds, path="/input/rows/0/timestamp"):
    try:
        day = utc_from_tick(tick, path).astimezone(zone).date()
    except (ValueError, OverflowError) as error:
        raise ContractError(
            "unsupported_clock", path, "local date outside calendar domain"
        ) from error
    result = {"localDate": day.isoformat()}
    if require_bounds:
        try:
            tomorrow = day + timedelta(days=1)
        except OverflowError as error:
            raise ContractError(
                "unsupported_clock", path, "next midnight outside calendar domain"
            ) from error
        start, end = (
            unique_midnight(day, zone, path),
            unique_midnight(tomorrow, zone, path),
        )
        if end <= start:
            raise ContractError("unsupported_clock", path, "nonincreasing daily UTC bounds")
        result.update(
            startMidnightMicros=str(start),
            endMidnightMicros=str(end),
            spanMicroseconds=str(end - start),
        )
    return result


def sequence(rows):
    ticks = []
    for index, row in enumerate(rows):
        path = f"/input/rows/{index}/timestamp"
        tick = parse_clock(row, path)
        if ticks and tick <= ticks[-1]:
            raise ContractError("invalid_timestamp", path, "strict original clock order required")
        ticks.append(tick)
    return ticks
