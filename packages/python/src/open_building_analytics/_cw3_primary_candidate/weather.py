"""Private per-column original weather as-of and full frame preparation.

Witness16b runner62–164. NaT/duplicates/order and source nanosecond conversion
failures remain observable. No hidden source/equipment/domain narrowing is added.
"""

from typing import cast

import numpy as np
import pandas as pd

from . import oat, weather_math

WEATHER_ROLES = frozenset((weather_math.DRY, weather_math.RH, weather_math.DEW, weather_math.WET))


def utc_nanoseconds(index: pd.Index) -> np.ndarray:
    timestamps = pd.DatetimeIndex(index)
    if timestamps.tz is None:
        timestamps = timestamps.tz_localize("UTC")
    return timestamps.tz_convert("UTC").as_unit("ns").asi8


def asof(weather: pd.DataFrame, index: pd.Index, bound_seconds: float = 1500.0) -> pd.DataFrame:
    result = pd.DataFrame(index=index)
    if (
        not isinstance(index, pd.DatetimeIndex)
        or not isinstance(weather.index, pd.DatetimeIndex)
        or not len(index)
    ):
        return weather.reindex(index)
    target = utc_nanoseconds(index)
    bound = np.int64(round(float(bound_seconds) * 1e9))
    for role in weather.columns:
        samples = weather[role].dropna()
        if samples.empty:
            result[role] = (
                pd.Series(np.nan, index=index, dtype=float)
                if weather[role].dtype.kind in "fiu"
                else None
            )
            continue
        samples = cast(pd.Series, samples[~samples.index.duplicated(keep="last")]).sort_index()
        observed = utc_nanoseconds(samples.index)
        position = np.searchsorted(observed, target, side="right") - 1
        usable = (position >= 0) & (target - observed[np.clip(position, 0, None)] <= bound)
        values = samples.to_numpy()[np.clip(position, 0, None)]
        series = pd.Series(
            values, index=index, dtype=samples.dtype if samples.dtype.kind in "fiub" else object
        )
        result[role] = series.where(usable)
    return result


def age(series: pd.Series, index: pd.DatetimeIndex) -> tuple[pd.Series, pd.Series]:
    samples = cast(pd.Series, pd.to_numeric(series, errors="coerce")).dropna()
    missing = pd.Series(np.nan, index=index, dtype=float)
    if samples.empty or not len(index):
        return missing, missing.copy()
    samples = cast(pd.Series, samples[~samples.index.duplicated(keep="last")]).sort_index()
    observed, target = utc_nanoseconds(samples.index), utc_nanoseconds(index)
    position = np.searchsorted(observed, target, side="right") - 1
    usable = position >= 0
    safe_position = np.clip(position, 0, None)
    values = pd.Series(samples.to_numpy(dtype=float)[safe_position], index=index).where(usable)
    elapsed = pd.Series((target - observed[safe_position]) / 1e9, index=index).where(usable)
    return values, elapsed


def merge(frame: pd.DataFrame, weather: pd.DataFrame | None) -> pd.DataFrame:
    result = frame.copy()
    if weather is not None and not weather.empty:
        sidecar = weather_math.enrich(weather)
        if (
            weather_math.DRY in sidecar.columns
            and isinstance(result.index, pd.DatetimeIndex)
            and isinstance(sidecar.index, pd.DatetimeIndex)
        ):
            result["web_oat_own"] = (
                pd.to_numeric(result[weather_math.DRY], errors="coerce")
                if weather_math.DRY in result.columns
                else pd.Series(float("nan"), index=result.index)
            )
            result["web_oat_site"], result["web_oat_site_age_s"] = age(
                cast(pd.Series, sidecar[weather_math.DRY]), result.index
            )
        aligned = asof(sidecar, result.index)
        for role in aligned.columns:
            if role not in result.columns:
                result[role] = aligned[role]
            elif role.startswith("wx_") and result[role].notna().sum() == 0:
                result[role] = aligned[role]
            elif role in WEATHER_ROLES and result[role].isna().any():
                result[role] = result[role].where(result[role].notna(), aligned[role])
    return oat.apply(weather_math.derive(result))
