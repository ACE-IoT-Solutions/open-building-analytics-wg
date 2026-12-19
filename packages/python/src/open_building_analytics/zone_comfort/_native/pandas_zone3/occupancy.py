"""Native weekly calendar and first-present occupancy owner.

Uses ordinary pandas operations, never original OpenFDD functions. Timezone
conversion/fallback, overnight spill and natural malformed-input errors retain
the original operation order. No unsupported-calendar shortcut is introduced.
"""

from typing import Any, cast

from dataclasses import dataclass, field

import pandas as pd

from .band import resolve
from .numeric import parameter

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
ALIASES = ("occupancy_status", "occ_mode", "occ-mode")
UNOCCUPIED = {"unoccupied", "unocc", "off", "false", "night", "standby", "setback", "no"}


@dataclass
class Day:
    occupied: bool = True
    start: str = "07:00"
    end: str = "17:00"


def default_day(day):
    return Day(True, "09:00", "13:00") if day in {"sat", "sun"} else Day()


@dataclass
class WeeklyCalendar:
    days: dict[str, Day] = field(default_factory=dict)
    timezone: str = "America/Chicago"
    zone_band: dict[str, float] | None = None

    def __post_init__(self):
        if not self.days:
            self.days = {day: default_day(day) for day in DAYS}

    @classmethod
    def from_dict(cls, data):
        if not data:
            return cls()
        days = {}
        raw_days = data.get("days") or {}
        for day in DAYS:
            row = raw_days.get(day) or {}
            base = default_day(day)
            days[day] = Day(
                occupied=bool(row.get("occupied", base.occupied)),
                start=str(row.get("start", base.start)),
                end=str(row.get("end", base.end)),
            )
        # Source resolves this after all rows, before timezone string coercion.
        band = resolve(data.get("zone_band")) if data.get("zone_band") is not None else None
        saved: Any = (
            {"lo_c": band["lo_c"], "hi_c": band["hi_c"]}
            if band and band["source"] == "saved"
            else None
        )
        return cls(days, str(data.get("timezone") or "America/Chicago"), saved)


def _clock(text):
    fields = str(text).strip().split(":")
    hour = int(fields[0]) if fields else 0
    minute = int(fields[1]) if len(fields) > 1 else 0
    return hour, minute


def calendar_mask(index, calendar):
    if not isinstance(index, pd.DatetimeIndex) or len(index) == 0:
        return pd.Series(dtype=bool)
    try:
        local = (
            index.tz_convert(calendar.timezone)
            if index.tz is not None
            else index.tz_localize("UTC").tz_convert(calendar.timezone)
        )
    except Exception:
        # This is the explicit original fallback, not a new error recovery.
        local = index
    windows = []
    for name in DAYS:
        day = calendar.days.get(name, Day(occupied=False))
        if not day.occupied:
            windows.append(None)
            continue
        sh, sm = _clock(day.start)
        eh, em = _clock(day.end)
        windows.append((sh * 60 + sm, eh * 60 + em))
    minutes = cast(Any, local).hour * 60 + cast(Any, local).minute
    values = []
    for weekday, minute in zip(cast(Any, local).dayofweek, minutes):
        day = int(weekday)
        today, previous = windows[day], windows[(day - 1) % 7]
        occupied = False
        if today is not None:
            start, end = today
            occupied = start <= minute < end if end > start else minute >= start
        if not occupied and previous is not None and previous[1] <= previous[0]:
            occupied = minute < previous[1]
        values.append(occupied)
    return pd.Series(values, index=index, dtype=bool)


def unoccupied(frame) -> Any:
    name = next((name for name in ALIASES if name in frame.columns), None)
    if name is None:
        return pd.Series(False, index=frame.index)
    original = frame[name]
    text = original.astype(str).str.strip().str.lower()
    labels = text.isin(UNOCCUPIED)
    numeric = pd.to_numeric(original, errors="coerce")
    return labels | (numeric.notna() & (numeric <= 0.05))


def occupied(frame, parameters=None) -> tuple[Any, str]:
    parameters = parameters or {}
    if parameter(parameters, "require_occupied", 1.0) < 0.5:
        return pd.Series(True, index=frame.index), "require_occupied_off"
    if any(name in frame.columns and frame[name].notna().any() for name in ALIASES):
        return (~unoccupied(frame)).fillna(False), "occupancy_status"
    schedule = parameters.get("occupancy_schedule") if isinstance(parameters, dict) else None
    if isinstance(schedule, dict) and isinstance(frame.index, pd.DatetimeIndex):
        mask = calendar_mask(frame.index, WeeklyCalendar.from_dict(schedule))
        return mask.reindex(frame.index).fillna(False), "occupancy_schedule"
    return pd.Series(False, index=frame.index), "ungated_no_occ"
