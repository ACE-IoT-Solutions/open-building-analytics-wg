"""Local frame/sidecar weather context; no network or external provider fallback."""

from typing import Any
import pandas as pd
from .weather_math import TEMP, RH, DEW, enrich, derive
from .weather_align import asof, value_age
from .vocabulary import weather_roles

BAS = "outdoor_air_intake_temperature"


def has_web(frame):
    return (
        False
        if frame is None or frame.empty
        else TEMP in frame.columns and bool(frame[TEMP].notna().any())
    )


def has_bas(frame):
    if frame is None or frame.empty:
        return False
    if "has_bas_oat" in frame.attrs:
        return bool(frame.attrs["has_bas_oat"])
    return "bas-outside-air-temp" in frame.columns and bool(
        frame["bas-outside-air-temp"].notna().any()
    )


def effective(frame: Any) -> Any:
    if frame is None or frame.empty:
        return frame
    output = frame.copy()
    bas = BAS in output.columns and bool(output[BAS].notna().any())
    if bas:
        output["bas-outside-air-temp"] = pd.to_numeric(output[BAS], errors="coerce")
    web = has_web(output)
    if web:
        output["oa_t_effective"] = pd.to_numeric(output[TEMP], errors="coerce")
        source = "web"
    elif bas:
        output["oa_t_effective"] = pd.to_numeric(output[BAS], errors="coerce")
        source = "bas"
    else:
        source = None
    output.attrs["oa_t_effective_source"] = source
    output.attrs["has_web_weather"] = web
    output.attrs["has_bas_oat"] = bas
    if source is not None:
        output["oa_t_effective_source"] = source
    return output


def merge(frame: Any, sidecar: Any) -> Any:
    output = frame.copy()
    if sidecar is not None and not sidecar.empty:
        weather = enrich(sidecar)
        if (
            TEMP in weather.columns
            and isinstance(output.index, pd.DatetimeIndex)
            and isinstance(weather.index, pd.DatetimeIndex)
        ):
            output["web_oat_own"] = (
                pd.to_numeric(output[TEMP], errors="coerce")
                if TEMP in output.columns
                else pd.Series(float("nan"), index=output.index)
            )
            output["web_oat_site"], output["web_oat_site_age_s"] = value_age(
                weather[TEMP], output.index
            )
        aligned = asof(weather, output.index)
        for column in aligned.columns:
            if column not in output.columns:
                output[column] = aligned[column]
            elif column.startswith("wx_") and output[column].notna().sum() == 0:
                output[column] = aligned[column]
            elif column in weather_roles() and output[column].isna().any():
                output[column] = output[column].where(output[column].notna(), aligned[column])
    return effective(derive(output))


def inject(frame: Any) -> Any:
    if frame is None or frame.empty or has_bas(frame):
        return frame
    if "oa_t_effective" not in frame.columns or not bool(frame["oa_t_effective"].notna().any()):
        return frame
    output = frame.copy()
    output[BAS] = pd.to_numeric(output["oa_t_effective"], errors="coerce")
    output.attrs["oa_t_injected_from"] = output.attrs.get("oa_t_effective_source") or "web"
    return output


def available(frame):
    if DEW in frame.columns and frame[DEW].notna().any():
        return True
    if TEMP in frame.columns and RH in frame.columns:
        return frame[TEMP].notna().any() and frame[RH].notna().any()
    return False


def metrics(frame):
    source = frame.attrs.get("oa_t_effective_source")
    if source is None and "oa_t_effective_source" in frame.columns:
        values = frame["oa_t_effective_source"].dropna()
        source = str(values.iloc[0]) if len(values) else None
    web = bool(frame.attrs.get("has_web_weather", has_web(frame)))
    bas = has_bas(frame)
    output = dict(weather_source=source, has_web_weather=web, has_bas_oat=bas, oa_t_source=source)
    if bas and web:
        role = "bas-outside-air-temp" if "bas-outside-air-temp" in frame.columns else BAS
        difference = (
            (
                pd.to_numeric(frame[role], errors="coerce")
                - pd.to_numeric(frame[TEMP], errors="coerce")
            )
            .abs()
            .dropna()
        )
        if len(difference):
            output["oat_meteo_mean_abs_diff_f"] = round(float(difference.mean()), 3)
            output["oat_meteo_max_abs_diff_f"] = round(float(difference.max()), 3)
    return output
