"""Unlinked clock/label owner; constructors require reviewed component evidence.

This is not a timezone string resolver. All keys, hashes and Source labels are
selected from trusted frozen resource metadata, never from a caller read path.
"""

from dataclasses import dataclass
from datetime import timedelta, timezone
import hashlib
from io import BytesIO
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class ClockOwner:
    math_timezone: object
    source_timezone_label: str
    caller_timezone: str
    resource_key: str | None
    resource_sha256: str | None
    source_provider: str

    def labels(self, index):
        """Render only an actual index retaining this exact math owner.

        Values and ticks still come from the actual outgoing index. This method
        cannot attach caller labels to an unrelated, converted or merged index.
        """
        if index.tz is not self.math_timezone:
            raise ValueError("Actual index no longer has its declared clock owner")
        return {
            "timezone": self.source_timezone_label,
            "dtype": "datetime64[" + index.unit + ", " + self.source_timezone_label + "]",
        }


def file_clock(*, caller, key, body, expected_sha256, source_label, source_provider):
    """Use complete TZif math, including full-second history and POSIX tail.

    Source dateutil's display filename is represented by source_label only.
    No native dateutil tzfile is constructed, and that label is never opened.
    Semantic equivalence is a pending component obligation, not asserted here.
    """
    if any(type(value) is not str for value in (caller, key, expected_sha256, source_label)):
        raise TypeError("Owned clock metadata requires exact strings")
    if type(body) is not bytes:
        raise TypeError("Owned TZif requires exact bytes")
    if hashlib.sha256(body).hexdigest() != expected_sha256:
        raise ValueError("Owned TZif digest differs from its trusted resource")
    math_timezone = ZoneInfo.from_file(BytesIO(body), key=key)
    return ClockOwner(math_timezone, source_label, caller, key, expected_sha256, source_provider)


def offset_clock(*, caller, seconds, source_label):
    """Exact-second primitive only; accepted Source offset grammar is separate."""
    if type(caller) is not str or type(source_label) is not str or type(seconds) is not int:
        raise TypeError("Owned offset requires exact metadata and integer seconds")
    math_timezone = timezone(timedelta(seconds=seconds))
    return ClockOwner(math_timezone, source_label, caller, None, None, "datetime.timezone")


def utc_clock(*, caller="UTC", source_label="UTC"):
    if type(caller) is not str or type(source_label) is not str:
        raise TypeError("Owned UTC labels require exact strings")
    return ClockOwner(timezone.utc, source_label, caller, None, None, "datetime.timezone")
