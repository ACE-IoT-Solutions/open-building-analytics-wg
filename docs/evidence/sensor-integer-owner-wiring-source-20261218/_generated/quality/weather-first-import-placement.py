"""Resolved weather context, stable as-of ordering and original SI annotations.

from .text import source_text
No network, equipment discovery or meteorological oracle is called. These are
explicit caller-provided context frames, separate from swept-role assessment.
"""

from .typing_helpers import numeric, series as typed_series, column
import numpy as np
import pandas as pd
from .roles import DOCUMENT

TEMPERATURE = "weather_service_air_temperature"
HUMIDITY = "weather_service_air_relative_humidity"
DEWPOINT = "weather_service_air_dew_point_temperature"
WETBULB = "weather_service_air_wet_bulb_temperature"
BAS = "outdoor_air_intake_temperature"
WEATHER_ROLES = {
    row["role"]
    for row in DOCUMENT["roles"]
    if (row.get("haystack") or {}).get("binding_scope") == "weather"
}


def dewpoint(temperature, humidity):
    dry = numeric(temperature)
    rh = numeric(humidity).clip(0.1, 100.0)
    gamma = np.log(rh / 100.0) + 17.625 * dry / (243.04 + dry)
    return pd.Series(243.04 * gamma / (17.625 - gamma), index=getattr(dry, "index", None))


def wetbulb(temperature, humidity):
    dry = numeric(temperature)
    rh = numeric(humidity).clip(5.0, 99.0)
    value = (
        dry * np.arctan(0.151977 * np.sqrt(rh + 8.313659))
        + np.arctan(dry + rh)
        - np.arctan(rh - 1.676331)
        + 0.00391838 * rh**1.5 * np.arctan(0.023101 * rh)
        - 4.686035
    )
    return pd.Series(value, index=getattr(dry, "index", None))


def derive(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    if {TEMPERATURE, HUMIDITY}.issubset(result.columns):
        for column, compute in [(DEWPOINT, dewpoint), (WETBULB, wetbulb)]:
            if column not in result or result[column].notna().sum() == 0:
                result[column] = compute(result[TEMPERATURE], result[HUMIDITY])
    return result


def enriched(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    aliases = {
        TEMPERATURE: [
            TEMPERATURE,
            "web_oa_temp",
            "web_outside_air_temp",
            "outside_air_temp_f",
            "temperature_2m",
            "temp_f",
            "dry_bulb_f",
            BAS,
            "oat",
        ],
        HUMIDITY: ["relative_humidity_2m", "rh", "humidity", "outside_air_humidity", "oa_rh"],
        DEWPOINT: ["dewpoint_2m", "dew_point_f", "dewpoint_f", "oa_dewpoint", "dp_f"],
    }
    for canonical, names in aliases.items():
        if canonical not in result:
            for name in names:
                if name in result and result[name].notna().any():
                    result = result.rename(columns={name: canonical})
                    break
        if canonical == TEMPERATURE and canonical not in result:
            for name in result.columns:
                lowered = name.lower()
                if "temp" in lowered and "dew" not in lowered and ("wet" not in lowered):
                    result = result.rename(columns={name: canonical})
                    break
    return derive(result)


def utc_ticks(index: pd.Index) -> np.ndarray:
    labels = pd.DatetimeIndex(index)
    if labels.tz is None:
        labels = labels.tz_localize("UTC")
    return labels.tz_convert("UTC").as_unit("ns").asi8


def aligned(frame: pd.DataFrame, index: pd.Index) -> pd.DataFrame:
    if (
        not isinstance(index, pd.DatetimeIndex)
        or not isinstance(frame.index, pd.DatetimeIndex)
        or (not len(index))
    ):
        return frame.reindex(index)
    out = pd.DataFrame(index=index)
    target = utc_ticks(index)
    bound = np.int64(round(1500.0 * 1000000000.0))
    for name in frame:
        series = frame[name].dropna()
        if series.empty:
            out[name] = (
                pd.Series(np.nan, index=index, dtype=float)
                if frame[name].dtype.kind in "fiu"
                else None
            )
            continue
        series = typed_series(series[~series.index.duplicated(keep="last")]).sort_index()
        ticks = utc_ticks(series.index)
        position = np.searchsorted(ticks, target, side="right") - 1
        valid = (position >= 0) & (target - ticks[np.clip(position, 0, None)] <= bound)
        values = series.to_numpy()[np.clip(position, 0, None)]
        out[name] = pd.Series(
            values, index=index, dtype=series.dtype if series.dtype.kind in "fiub" else object
        ).where(valid)
    return out


def value_and_age(series: pd.Series, index: pd.DatetimeIndex):
    series = numeric(series).dropna()
    missing = pd.Series(np.nan, index=index, dtype=float)
    if series.empty or not len(index):
        return (missing, missing.copy())
    series = typed_series(series[~series.index.duplicated(keep="last")]).sort_index()
    ticks, target = (utc_ticks(series.index), utc_ticks(index))
    position = np.searchsorted(ticks, target, side="right") - 1
    valid = position >= 0
    safe = np.clip(position, 0, None)
    values = pd.Series(series.to_numpy(dtype=float)[safe], index=index).where(valid)
    age = pd.Series((target - ticks[safe]) / 1000000000.0, index=index).where(valid)
    return (values, age)


def has_web(frame: pd.DataFrame) -> bool:
    return not frame.empty and TEMPERATURE in frame and bool(frame[TEMPERATURE].notna().any())


def has_bas(frame: pd.DataFrame) -> bool:
    if frame.empty:
        return False
    if "has_bas_oat" in frame.attrs:
        return bool(frame.attrs["has_bas_oat"])
    return "bas-outside-air-temp" in frame and bool(frame["bas-outside-air-temp"].notna().any())


def prepare(frame: pd.DataFrame, weather: pd.DataFrame | None, skip: bool) -> pd.DataFrame:
    if skip:
        return frame
    out = frame.copy()
    if weather is not None and (not weather.empty):
        context = enriched(weather)
        if (
            TEMPERATURE in context
            and isinstance(out.index, pd.DatetimeIndex)
            and isinstance(context.index, pd.DatetimeIndex)
        ):
            out["web_oat_own"] = (
                numeric(out[TEMPERATURE])
                if TEMPERATURE in out
                else pd.Series(np.nan, index=out.index)
            )
            out["web_oat_site"], out["web_oat_site_age_s"] = value_and_age(
                column(context, TEMPERATURE), out.index
            )
        context = aligned(context, out.index)
        for name in context:
            if name not in out or (name.startswith("wx_") and out[name].notna().sum() == 0):
                out[name] = context[name]
            elif name in WEATHER_ROLES and out[name].isna().any():
                out[name] = out[name].where(out[name].notna(), context[name])
    out = derive(out)
    if out.empty:
        return out
    bas = BAS in out and bool(out[BAS].notna().any())
    web = has_web(out)
    source = None
    if bas:
        out["bas-outside-air-temp"] = numeric(out[BAS])
    if web or bas:
        source = "web" if web else "bas"
        out["oa_t_effective"] = numeric(out[TEMPERATURE if web else BAS])
        out["oa_t_effective_source"] = source
    out.attrs["oa_t_effective_source"] = source
    out.attrs["has_web_weather"] = web
    out.attrs["has_bas_oat"] = bas
    if not bas and "oa_t_effective" in out and out["oa_t_effective"].notna().any():
        out = out.copy()
        out[BAS] = numeric(out["oa_t_effective"])
        out.attrs["oa_t_injected_from"] = source or "web"
    return out


def metrics(frame: pd.DataFrame) -> dict:
    source = frame.attrs.get("oa_t_effective_source")
    if source is None and "oa_t_effective_source" in frame:
        values = frame["oa_t_effective_source"].dropna()
        source = source_text(values.iloc[0]) if len(values) else None
    web = bool(frame.attrs.get("has_web_weather", has_web(frame)))
    bas = has_bas(frame)
    result = dict(weather_source=source, has_web_weather=web, has_bas_oat=bas, oa_t_source=source)
    if web and bas:
        column = "bas-outside-air-temp" if "bas-outside-air-temp" in frame else BAS
        difference = (numeric(frame[column]) - numeric(frame[TEMPERATURE])).abs().dropna()
        if len(difference):
            result["oat_meteo_mean_abs_diff_f"] = round(float(difference.mean()), 3)
            result["oat_meteo_max_abs_diff_f"] = round(float(difference.max()), 3)
    return result
