"""Unlinked integer Gregorian decomposition and Source boxed-label owner.

This is not scalar Timestamp parsing and never asks native pandas to localize or
render a clock. The stdlib datetime shell preserves Source's provider interaction
while the real year and sub-microsecond remainder remain separate fields.
"""

from dataclasses import dataclass
from datetime import datetime

from clock_ticks_proposed import PER_SECOND


@dataclass(frozen=True)
class Parts:
    year: int
    month: int
    day: int
    hour: int
    minute: int
    second: int
    microsecond: int
    nanosecond: int


def leap_year(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def split_ticks(value: int, unit: str) -> Parts:
    """Proleptic Gregorian inverse of days since1970; Python floor division."""
    seconds, fraction = divmod(value, PER_SECOND[unit])
    days, daytime = divmod(seconds, 86400)
    shifted = days + 719468
    era, within_era = divmod(shifted, 146097)
    within_year = (
        within_era - within_era // 1460 + within_era // 36524 - within_era // 146096
    ) // 365
    year = within_year + era * 400
    day_of_year = within_era - (365 * within_year + within_year // 4 - within_year // 100)
    march_month = (5 * day_of_year + 2) // 153
    day = day_of_year - (153 * march_month + 2) // 5 + 1
    month = march_month + (3 if march_month < 10 else -9)
    year += int(month <= 2)
    hour, remainder = divmod(daytime, 3600)
    minute, second = divmod(remainder, 60)
    nano_fraction = fraction * (1000000000 // PER_SECOND[unit])
    microsecond, nanosecond = divmod(nano_fraction, 1000)
    return Parts(year, month, day, hour, minute, second, microsecond, nanosecond)


class SourceStamp(datetime):
    """Private ephemeral label shell, never installed as a DataFrame index."""

    __slots__ = ("logical_year", "sub_microsecond")

    def __new__(cls, parts: Parts, provider=None, fold: int = 0):
        real_year = parts.year
        shell_year = real_year if 1 <= real_year <= 9999 else 1972 if leap_year(real_year) else 1970
        result = datetime.__new__(
            cls,
            shell_year,
            parts.month,
            parts.day,
            parts.hour,
            parts.minute,
            parts.second,
            parts.microsecond,
            provider,
            fold=fold,
        )
        result.logical_year = real_year
        result.sub_microsecond = parts.nanosecond
        return result

    @property
    def year(self) -> int:
        return self.logical_year

    def toordinal(self) -> int:
        # Source Timestamp2869–2877; no independent year-domain gate is added.
        try:
            value = datetime(
                self.logical_year,
                self.month,
                self.day,
                self.hour,
                self.minute,
                self.second,
                self.microsecond,
                self.tzinfo,
                fold=self.fold,
            )
        except ValueError as error:
            raise NotImplementedError(
                "toordinal not yet supported on Timestamps which "
                "are outside the range of Python's standard library. "
            ) from error
        return value.toordinal()

    def __str__(self) -> str:
        # Use the real provider interaction of the datetime shell, not a guessed
        # suffix from the mathematical UTC offset. Dateutil can inspect our real
        # year/toordinal; a C provider can inspect the shell's C datetime fields.
        base = datetime.isoformat(self, sep=" ", timespec="auto")
        year = format(self.logical_year, "04d")
        body = year + "-" + base.split("-", 1)[1]
        if not self.sub_microsecond:
            return body
        time_start = len(year) + 7
        offset_start = max(body.rfind("+", time_start), body.rfind("-", time_start))
        clock = body if offset_start < 0 else body[:offset_start]
        suffix = "" if offset_start < 0 else body[offset_start:]
        if self.microsecond:
            clock += format(self.sub_microsecond, "03d")
        else:
            clock += "." + format(self.sub_microsecond, "09d")
        return clock + suffix
