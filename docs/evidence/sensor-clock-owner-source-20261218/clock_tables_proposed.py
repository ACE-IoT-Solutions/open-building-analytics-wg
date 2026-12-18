"""Unlinked Source-policy transition assembly from authenticated owned TZif.

The pure stdlib ZoneInfo loader reads only the supplied immutable bytes. It does
not resolve a caller name, inspect host TZPATH, or change any process-wide cache.
Source display labels and the decision that a named key has a trustworthy twin
belong to the separate authenticated lookup owner, not to this from_file object.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
from zoneinfo import ZoneInfo as ApiZoneInfo
from zoneinfo._zoneinfo import ZoneInfo as TableZoneInfo

from clock_ticks_proposed import MINIMUM, PER_SECOND, TransitionTable


NANOSECONDS = PER_SECOND["ns"]
MIN_TRANS_SECONDS = -(-MINIMUM // NANOSECONDS)
UTC_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def signed64(value: int) -> int:
    """Exact two's-complement int64 array multiplication used by Source cache."""
    return (value + (1 << 63)) % (1 << 64) - (1 << 63)


@dataclass(frozen=True)
class OwnedZone:
    table_provider: TableZoneInfo
    api_provider: ApiZoneInfo
    data_sha256: str
    source_cache_authenticated: bool


def owned_zone(
    body: bytes, expected_sha256: str, key: str, *, source_cache_authenticated: bool
) -> OwnedZone:
    """Factory-only trusted DATA/key/Source-route; no caller file opening.

    The authenticated route describes the original Source object's key relation,
    not whether these native from_file objects themselves can be pickled.
    """
    if type(body) is not bytes or hashlib.sha256(body).hexdigest() != expected_sha256:
        raise ValueError("Owned timezone DATA hash mismatch")
    return OwnedZone(
        TableZoneInfo.from_file(BytesIO(body), key=key),
        ApiZoneInfo.from_file(BytesIO(body), key=key),
        expected_sha256,
        source_cache_authenticated,
    )


def transition_table(owned: OwnedZone, unit: str) -> TransitionTable:
    """Handwritten Source timezones419–509 table and Localizer scaling.

    The caller must have authenticated the original accepted key/DATA relation.
    Merely supplying an arbitrary from_file key does not establish a Source twin.
    Recurrence data comes from the pinned stdlib parser; Source's verify-and-drop
    behavior remains part of assembly, rather than assuming every flattened tail.
    """
    if not owned.source_cache_authenticated:
        return TransitionTable.provider_only(unit)
    zone = owned.table_provider
    if zone._fixed_offset:
        seconds = int(zone._tz_after.utcoff.total_seconds())
        return TransitionTable.from_nanoseconds(
            (MINIMUM,), (signed64(seconds * NANOSECONDS),), unit, False
        )
    transitions = list(zone._trans_utc)
    offsets = [int(info.utcoff.total_seconds()) for info in zone._ttinfos]
    has_future = zone._tz_after is not None and hasattr(zone._tz_after, "transitions")
    if has_future:
        recurrence = zone._tz_after
        standard = int(recurrence.std.utcoff.total_seconds())
        daylight = int(recurrence.dst.utcoff.total_seconds())
        if transitions:
            last_historical = transitions[-1]
            try:
                last_year = (UTC_EPOCH + timedelta(seconds=last_historical)).year
            except (OSError, OverflowError, ValueError):
                last_year = 1970
        else:
            last_historical, last_year = 0, 1970
        future = []
        for year in range(last_year, 2100):
            try:
                pair = recurrence.transitions(year)
                if not pair:
                    break
                begin_local, end_local = pair
                begin_utc = begin_local - standard
                end_utc = end_local - daylight
                if begin_utc > last_historical:
                    future.append((begin_utc, daylight))
                if end_utc > last_historical:
                    future.append((end_utc, standard))
            except Exception:
                # Source's narrow recurrence-generation block catches these;
                # this is not a catch around input admission or detector work.
                break
        future.sort()
        valid = True
        try:
            for tick, delta in future:
                probe = UTC_EPOCH + timedelta(seconds=tick + 1)
                actual = probe.astimezone(owned.api_provider).utcoffset().total_seconds()
                if int(actual) != delta:
                    valid = False
                    break
        except (OSError, OverflowError, ValueError):
            valid = False
        if valid:
            for tick, delta in future:
                transitions.append(tick)
                offsets.append(delta)
    before = int(zone._tti_before.utcoff.total_seconds())
    if transitions and transitions[0] < MIN_TRANS_SECONDS:
        del transitions[0]
        del offsets[0]
    transition_ns = (MINIMUM, *(signed64(tick * NANOSECONDS) for tick in transitions))
    offset_ns = (signed64(before * NANOSECONDS), *(signed64(x * NANOSECONDS) for x in offsets))
    return TransitionTable.from_nanoseconds(transition_ns, offset_ns, unit, has_future)
