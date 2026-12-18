"""Exact owned microticks for numeric weather; no nanosecond range narrowing."""

from bisect import bisect_right
from typing import cast

import pandas as pd

from .._cw3_primary_candidate import weather_math


def prepare(
    frame: pd.DataFrame, ticks: list[int], weather: pd.DataFrame, observed_ticks: list[int]
) -> pd.DataFrame:
    result = frame.copy()
    if len(weather) and len(weather.columns):
        sidecar = weather_math.derive(weather.copy())
        for role in sidecar.columns:
            raw = cast(pd.Series, sidecar[role])
            known = [
                (tick, value)
                for tick, value in zip(observed_ticks, raw, strict=True)
                if pd.notna(value)
            ]
            clocks = [tick for tick, _ in known]
            values = []
            for tick in ticks:
                position = bisect_right(clocks, tick) - 1
                values.append(
                    known[position][1]
                    if position >= 0 and tick - clocks[position] <= 1_500_000_000
                    else float("nan")
                )
            aligned = pd.Series(values, index=result.index, dtype=float)
            if role not in result.columns:
                result[role] = aligned
            else:
                own = cast(pd.Series, result[role])
                result[role] = own.where(own.notna(), aligned)
    return weather_math.derive(result)
