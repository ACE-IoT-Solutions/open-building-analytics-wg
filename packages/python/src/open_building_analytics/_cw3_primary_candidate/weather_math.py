"""Private source-compatible canonical weather math and column enrichment.

Witness16b weather_psychrometrics.py50–146. Names containing _f are preserved
source aliases here, never evidence for a new inferred Fahrenheit conversion.
"""

from typing import cast

import numpy as np
import pandas as pd

DRY = "weather_service_air_temperature"
RH = "weather_service_air_relative_humidity"
DEW = "weather_service_air_dew_point_temperature"
WET = "weather_service_air_wet_bulb_temperature"


def dewpoint(dry: pd.Series, humidity: pd.Series) -> pd.Series:
    temperature = cast(pd.Series, pd.to_numeric(dry, errors="coerce"))
    rh = cast(pd.Series, pd.to_numeric(humidity, errors="coerce")).clip(0.1, 100.0)
    gamma = np.log(rh / 100.0) + (17.625 * temperature) / (243.04 + temperature)
    value = (243.04 * gamma) / (17.625 - gamma)
    return pd.Series(value, index=getattr(temperature, "index", None))


def wetbulb(dry: pd.Series, humidity: pd.Series) -> pd.Series:
    temperature = cast(pd.Series, pd.to_numeric(dry, errors="coerce"))
    rh = cast(pd.Series, pd.to_numeric(humidity, errors="coerce")).clip(5.0, 99.0)
    value = (
        temperature * np.arctan(0.151977 * np.sqrt(rh + 8.313659))
        + np.arctan(temperature + rh)
        - np.arctan(rh - 1.676331)
        + 0.00391838 * rh**1.5 * np.arctan(0.023101 * rh)
        - 4.686035
    )
    return pd.Series(value, index=getattr(temperature, "index", None))


def derive(frame: pd.DataFrame) -> pd.DataFrame:
    if DRY in frame.columns and RH in frame.columns:
        if DEW not in frame.columns or frame[DEW].notna().sum() == 0:
            frame[DEW] = dewpoint(cast(pd.Series, frame[DRY]), cast(pd.Series, frame[RH]))
        if WET not in frame.columns or frame[WET].notna().sum() == 0:
            frame[WET] = wetbulb(cast(pd.Series, frame[DRY]), cast(pd.Series, frame[RH]))
    return frame


def enrich(frame: pd.DataFrame) -> pd.DataFrame:
    if frame is None or frame.empty:
        return frame
    out = frame.copy()
    aliases = {
        DRY: (
            DRY,
            "web_oa_temp",
            "web_outside_air_temp",
            "outside_air_temp_f",
            "temperature_2m",
            "temp_f",
            "dry_bulb_f",
            "outdoor_air_intake_temperature",
            "oat",
        ),
        RH: ("relative_humidity_2m", "rh", "humidity", "outside_air_humidity", "oa_rh"),
        DEW: ("dewpoint_2m", "dew_point_f", "dewpoint_f", "oa_dewpoint", "dp_f"),
    }
    for canonical, names in aliases.items():
        if canonical not in out.columns:
            for name in names:
                if name in out.columns and out[name].notna().any():
                    out = out.rename(columns={name: canonical})
                    break
            if canonical == DRY and DRY not in out.columns:
                for column in out.columns:
                    key = column.lower()
                    if "temp" in key and "dew" not in key and "wet" not in key:
                        out = out.rename(columns={column: DRY})
                        break
    return derive(out)
