"""Private effective-OAT provenance retained even for condenser-water rules.

Witness16b weather_resolver.py28–136. This affects complete result metadata and
plot companions; it is not a replacement for the primary wet-bulb predicate.
"""

from typing import Any, cast

import pandas as pd

from .weather_math import DRY

BAS = "outdoor_air_intake_temperature"
BAS_COPY = "bas-outside-air-temp"
EFFECTIVE = "oa_t_effective"
SOURCE = "oa_t_effective_source"


def has_web(frame: pd.DataFrame) -> bool:
    return (
        frame is not None
        and not frame.empty
        and DRY in frame.columns
        and bool(frame[DRY].notna().any())
    )


def has_bas(frame: pd.DataFrame) -> bool:
    if frame is None or frame.empty:
        return False
    if "has_bas_oat" in frame.attrs:
        return bool(frame.attrs["has_bas_oat"])
    return BAS_COPY in frame.columns and bool(frame[BAS_COPY].notna().any())


def apply(frame: pd.DataFrame) -> pd.DataFrame:
    if frame is None or frame.empty:
        return frame
    out = frame.copy()
    bas_present = BAS in out.columns and bool(out[BAS].notna().any())
    if bas_present:
        out[BAS_COPY] = pd.to_numeric(out[BAS], errors="coerce")
    web_present = has_web(out)
    source = None
    if web_present:
        out[EFFECTIVE] = pd.to_numeric(out[DRY], errors="coerce")
        source = "web"
    elif bas_present:
        out[EFFECTIVE] = pd.to_numeric(out[BAS], errors="coerce")
        source = "bas"
    out.attrs.update({SOURCE: source, "has_web_weather": web_present, "has_bas_oat": bas_present})
    if source is not None:
        out[SOURCE] = source
    return out


def inject(frame: pd.DataFrame) -> pd.DataFrame:
    if frame is None or frame.empty or has_bas(frame):
        return frame
    if EFFECTIVE not in frame.columns or not bool(frame[EFFECTIVE].notna().any()):
        return frame
    out = frame.copy()
    out[BAS] = pd.to_numeric(out[EFFECTIVE], errors="coerce")
    out.attrs["oa_t_injected_from"] = out.attrs.get(SOURCE) or "web"
    return out


def metrics(frame: pd.DataFrame) -> dict[str, Any]:
    source = frame.attrs.get(SOURCE)
    if source is None and SOURCE in frame.columns:
        samples = frame[SOURCE].dropna()
        source = str(samples.iloc[0]) if len(samples) else None
    web, bas = bool(frame.attrs.get("has_web_weather", has_web(frame))), has_bas(frame)
    out: dict[str, Any] = {
        "weather_source": source,
        "has_web_weather": web,
        "has_bas_oat": bas,
        "oa_t_source": source,
    }
    if web and bas:
        bas_role = BAS_COPY if BAS_COPY in frame.columns else BAS
        left = cast(pd.Series, pd.to_numeric(frame[bas_role], errors="coerce"))
        right = cast(pd.Series, pd.to_numeric(frame[DRY], errors="coerce"))
        difference = (left - right).abs().dropna()
        if len(difference):
            out["oat_meteo_mean_abs_diff_f"] = round(float(difference.mean()), 3)
            out["oat_meteo_max_abs_diff_f"] = round(float(difference.max()), 3)
    return out
