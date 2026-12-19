"""Native reached weather enrichment, retaining original empirical operation order."""

from typing import Any
import numpy as np
import pandas as pd

TEMP: str = "weather_service_air_temperature"
RH: str = "weather_service_air_relative_humidity"
DEW: str = "weather_service_air_dew_point_temperature"
WET: str = "weather_service_air_wet_bulb_temperature"


def dewpoint(temperature, humidity):
    temperature = pd.to_numeric(temperature, errors="coerce")
    humidity = pd.to_numeric(humidity, errors="coerce").clip(0.1, 100.0)
    a, b = 17.625, 243.04
    gamma = np.log(humidity / 100.0) + (a * temperature) / (b + temperature)
    value = (b * gamma) / (a - gamma)
    return pd.Series(value, index=getattr(temperature, "index", None))


def wetbulb(temperature, humidity):
    temperature = pd.to_numeric(temperature, errors="coerce")
    humidity = pd.to_numeric(humidity, errors="coerce").clip(5.0, 99.0)
    value = (
        temperature * np.arctan(0.151977 * np.sqrt(humidity + 8.313659))
        + np.arctan(temperature + humidity)
        - np.arctan(humidity - 1.676331)
        + 0.00391838 * humidity**1.5 * np.arctan(0.023101 * humidity)
        - 4.686035
    )
    return pd.Series(value, index=getattr(temperature, "index", None))


def derive(frame: Any) -> Any:
    if (DEW not in frame.columns or frame[DEW].notna().sum() == 0) and {TEMP, RH}.issubset(
        frame.columns
    ):
        frame[DEW] = dewpoint(frame[TEMP], frame[RH])
    if (WET not in frame.columns or frame[WET].notna().sum() == 0) and {TEMP, RH}.issubset(
        frame.columns
    ):
        frame[WET] = wetbulb(frame[TEMP], frame[RH])
    return frame


def enrich(frame: Any) -> Any:
    global TEMP
    if frame is None or frame.empty:
        return frame
    output = frame.copy()
    if TEMP not in output.columns:
        for name in (
            TEMP,
            "web_oa_temp",
            "web_outside_air_temp",
            "outside_air_temp_f",
            "temperature_2m",
            "temp_f",
            "dry_bulb_f",
            "outdoor_air_intake_temperature",
            "oat",
        ):
            if name in output.columns and output[name].notna().any():
                output = output.rename(columns={name: TEMP})
                break
        if TEMP not in output.columns:
            for name in output.columns:
                spelling = name.lower()
                if "temp" in spelling and "dew" not in spelling and "wet" not in spelling:
                    output = output.rename(columns={name: TEMP})
                    break
    for target, aliases in [
        (RH, ("relative_humidity_2m", "rh", "humidity", "outside_air_humidity", "oa_rh")),
        (DEW, ("dewpoint_2m", "dew_point_f", "dewpoint_f", "oa_dewpoint", "dp_f")),
    ]:
        if target not in output.columns:
            for name in aliases:
                if name in output.columns and output[name].notna().any():
                    output = output.rename(columns={name: target})
                    break
    # Sidecar enrich has conjunctive membership, unlike equipment derive's set guard.
    if DEW not in output.columns or output[DEW].notna().sum() == 0:
        if TEMP in output.columns and RH in output.columns:
            output[DEW] = dewpoint(output[TEMP], output[RH])
    if WET not in output.columns or output[WET].notna().sum() == 0:
        if TEMP in output.columns and RH in output.columns:
            output[WET] = wetbulb(output[TEMP], output[RH])
    return output
