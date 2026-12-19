"""Canonical weather with direct declared formula operands; no upstream import."""

import numpy as np
import pandas as pd
from ..zone_shared import weather as stages
from .numeric import column

TEMPERATURE = stages.TEMPERATURE
HUMIDITY = stages.HUMIDITY
DEWPOINT = stages.DEWPOINT
WETBULB = stages.WETBULB
BAS = stages.BAS
WEATHER_ROLES = stages.WEATHER_ROLES


def formula_operand(humidity):
    # Exact frozen wetbulb order: ratio clip first, then empirical factor100.
    ratio = pd.to_numeric(humidity, errors="coerce").clip(0.05, 0.99)
    return ratio * np.float64(100.0)


def dewpoint(temperature, humidity):
    dry = pd.to_numeric(temperature, errors="coerce")
    ratio = pd.to_numeric(humidity, errors="coerce").clip(0.001, 1.0)
    gamma = np.log(ratio) + (17.625 * dry) / (243.04 + dry)
    return pd.Series((243.04 * gamma) / (17.625 - gamma), index=getattr(dry, "index", None))


def wetbulb(temperature, humidity):
    dry = pd.to_numeric(temperature, errors="coerce")
    rh = formula_operand(humidity)
    value = (
        dry * np.arctan(0.151977 * np.sqrt(rh + 8.313659))
        + np.arctan(dry + rh)
        - np.arctan(rh - 1.676331)
        + 0.00391838 * rh**1.5 * np.arctan(0.023101 * rh)
        - 4.686035
    )
    return pd.Series(value, index=getattr(dry, "index", None))


def derive(frame):
    result = frame.copy()
    if {TEMPERATURE, HUMIDITY}.issubset(result):
        for role, compute in ((DEWPOINT, dewpoint), (WETBULB, wetbulb)):
            if role not in result or result[role].notna().sum() == 0:
                result[role] = compute(result[TEMPERATURE], result[HUMIDITY])
    return result


def enriched(frame):
    # All names here were explicitly bound with units before entry. Preserve
    # reachable alias/fallback order; never infer units from an alias spelling.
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
                if (
                    "temp" in lowered
                    and "dew" not in lowered
                    and "wet" not in lowered
                    and result.attrs.get("role_units", {}).get(name) == "degC"
                ):
                    result = result.rename(columns={name: canonical})
                    break
    return derive(result)


def prepare(frame, weather, skip):
    if skip:
        return frame
    out = frame.copy()
    if weather is not None and not weather.empty:
        context = enriched(weather)
        if (
            TEMPERATURE in context
            and isinstance(out.index, pd.DatetimeIndex)
            and isinstance(context.index, pd.DatetimeIndex)
        ):
            out["web_oat_own"] = column(out, TEMPERATURE)
            out["web_oat_site"], out["web_oat_site_age_s"] = stages.value_and_age(
                context[TEMPERATURE], out.index
            )
        context = stages.aligned(context, out.index)
        for name in context:
            if name not in out or (name.startswith("wx_") and out[name].notna().sum() == 0):
                out[name] = context[name]
            elif name in WEATHER_ROLES and out[name].isna().any():
                out[name] = out[name].where(out[name].notna(), context[name])
    out = derive(out)
    if out.empty:
        return out
    bas = BAS in out and bool(out[BAS].notna().any())
    web = stages.has_web(out)
    source = None
    if bas:
        out["bas-outside-air-temp"] = column(out, BAS)
    if web or bas:
        source = "web" if web else "bas"
        out["oa_t_effective"] = column(out, TEMPERATURE if web else BAS)
        out["oa_t_effective_source"] = source
    out.attrs.update(oa_t_effective_source=source, has_web_weather=web, has_bas_oat=bas)
    if not bas and "oa_t_effective" in out and out["oa_t_effective"].notna().any():
        out = out.copy()
        out[BAS] = column(out, "oa_t_effective")
        out.attrs["oa_t_injected_from"] = source or "web"
    return out


def metrics(frame):
    source = frame.attrs.get("oa_t_effective_source")
    if source is None and "oa_t_effective_source" in frame:
        values = frame["oa_t_effective_source"].dropna()
        source = str(values.iloc[0]) if len(values) else None
    web = bool(frame.attrs.get("has_web_weather", stages.has_web(frame)))
    bas = stages.has_bas(frame)
    result = dict(weather_source=source, has_web_weather=web, has_bas_oat=bas, oa_t_source=source)
    if web and bas:
        role = "bas-outside-air-temp" if "bas-outside-air-temp" in frame else BAS
        difference = (column(frame, role) - column(frame, TEMPERATURE)).abs().dropna()
        if len(difference):
            result["oat_meteo_mean_abs_diff_K"] = round(float(difference.mean()), 3)
            result["oat_meteo_max_abs_diff_K"] = round(float(difference.max()), 3)
    return result
