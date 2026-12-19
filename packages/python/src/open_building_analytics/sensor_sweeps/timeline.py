"""Native elapsed-time holds for the pinned pandas sweep policy.

These stages preserve caller labels. Ordering for value history is stable and
separate from the output mask's index; no synthetic UTC clock is introduced.
"""

from .typing_helpers import numeric
from .text import source_text
from dataclasses import dataclass
from typing import cast
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Interval:
    label: object
    fault: bool
    normal: float
    silence: float = 0.0
    restart: bool = False


def false_mask(index: pd.Index) -> pd.Series:
    return pd.Series(False, index=index, dtype=bool)


def seconds(index: pd.DatetimeIndex) -> np.ndarray:
    return index.as_unit("ns").asi8.astype("float64") / 1000000000.0


def numeric_history(series: pd.Series, poll: float) -> tuple[pd.Series, np.ndarray]:
    numbers = numeric(series)
    if isinstance(numbers.index, pd.DatetimeIndex):
        ordered = numbers.dropna().sort_index(kind="mergesort")
        return (ordered, seconds(cast(pd.DatetimeIndex, ordered.index)))
    positions = np.flatnonzero(numbers.notna().to_numpy())
    return (numbers.iloc[positions], positions.astype("float64") * max(float(poll), 1.0))


def observed_end(frame: pd.DataFrame, poll: float) -> float:
    if isinstance(frame.index, pd.DatetimeIndex):
        return float(seconds(pd.DatetimeIndex([frame.index.max()]))[0])
    return max(0, len(frame.index) - 1) * max(float(poll), 1.0)


def value_holds(
    frame: pd.DataFrame, series: pd.Series, mask: pd.Series, poll: float, cap_hours: float
) -> list[Interval]:
    history, ticks = numeric_history(series, poll)
    if history.empty:
        return []
    flags = mask.reindex(history.index).fillna(False).astype(bool)
    cap = max(0.0, float(cap_hours)) * 3600.0
    end = observed_end(frame, poll)
    rows = []
    for position, label in enumerate(history.index):
        following = float(ticks[position + 1]) if position + 1 < len(ticks) else end
        delta = max(0.0, following - float(ticks[position]))
        rows.append(
            Interval(
                label,
                bool(flags.iloc[position]),
                min(delta, cap),
                restart=position > 0 and ticks[position] - ticks[position - 1] > cap,
            )
        )
    return rows


def event_union(index: pd.Index, intervals: dict[str, list[Interval]]) -> pd.Series:
    combined = false_mask(index)
    for rows in intervals.values():
        for row in rows:
            if row.fault and row.normal > 0.0 or row.silence > 0.0:
                combined.loc[row.label] = True
    return combined


def confirmed_intervals(
    index: pd.Index, intervals: dict[str, list[Interval]], delay: float
) -> tuple[pd.Series, pd.Series, dict[str, pd.Series], dict[str, dict]]:
    raw, confirmed = (false_mask(index), false_mask(index))
    role_masks, role_hours = ({}, {})
    for role, rows in intervals.items():
        mask = false_mask(index)
        streak, fault_hours, silence_hours = (0.0, 0.0, 0.0)
        previous = False
        count = 0
        first: str | None = None
        last: str | None = None
        for row in rows:
            if not row.fault or not previous or row.restart:
                streak = 0.0
            if row.fault:
                streak += row.normal
            ready = row.fault and (delay <= 0.0 or streak >= delay)
            if ready:
                fault_hours += row.normal / 3600.0
            silence_hours += row.silence / 3600.0
            if row.fault and row.normal > 0.0 or row.silence > 0.0:
                raw.loc[row.label] = True
            if ready and row.normal > 0.0 or row.silence > 0.0:
                mask.loc[row.label] = True
                count += 1
                if first is None:
                    first = source_text(row.label)
                last = source_text(row.label)
            previous = row.fault
        role_masks[role] = mask
        total = fault_hours + silence_hours
        role_hours[role] = dict(
            fault_hours=total,
            silence_hours=silence_hours,
            faulted=total > 0.0,
            fault_samples=count,
            first_fault_timestamp=first,
            last_fault_timestamp=last,
        )
        confirmed |= mask
    return (raw, confirmed, role_masks, role_hours)
