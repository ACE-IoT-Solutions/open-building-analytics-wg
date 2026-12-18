"""Complete source-policy plot series selection; values retain their own index."""

from .text import source_text
from .typing_helpers import numeric
import json
from typing import cast
import pandas as pd
from .limits import ALLOWLISTS, DATA
from .quality import LITERALS
from .weather import DEWPOINT

TYPE_ALIASES = json.loads((DATA / "equipment-aliases.json").read_text())


def equipment_type(raw) -> str:
    if raw is None or not source_text(raw).strip():
        return ""
    text = source_text(raw).strip()
    key = "".join((char for char in text.upper() if char.isalnum()))
    compact = {
        "".join((char for char in alias if char.isalnum())): value
        for alias, value in TYPE_ALIASES.items()
    }
    return TYPE_ALIASES.get(key, compact.get(key, text.upper()))


def selected(frame: pd.DataFrame) -> dict[str, pd.Series]:
    result = {
        role: frame[role]
        for role in ALLOWLISTS["SV-RANGE"]
        if role in frame.columns and frame[role].notna().any()
    }
    temperature = any(
        (
            any((token in role.lower() for token in LITERALS["_TEMP_PLOT_MARKERS"]))
            or role.lower().endswith("-temp")
            or (role.lower().endswith("-sp") and "temp" in role.lower())
            for role in result
        )
    )
    pressure = any(
        (
            any((token in role.lower() for token in LITERALS["_PRESSURE_PLOT_MARKERS"]))
            for role in result
        )
    )
    companions = []
    if temperature and (not pressure):
        result.pop("supply_fan_command", None)
        result.pop("return_fan_command", None)
        companions.extend(LITERALS["_TEMP_PCT_COMPANIONS"])
    if pressure:
        companions.extend(LITERALS["_PRESSURE_PCT_COMPANIONS"])
    for role in companions:
        if role in frame and frame[role].notna().any():
            result[role] = frame[role]
    if result and (not any((role in result for role in LITERALS["_STATUS_BOOL_ROLES"]))):
        for role in LITERALS["_STATUS_BOOL_ROLES"]:
            if role in frame and frame[role].notna().any():
                result[role] = frame[role]
                break
        else:
            for role in LITERALS["_STATUS_CMD_FALLBACKS"]:
                if role in frame and frame[role].notna().any():
                    values = numeric(frame[role]).astype(float)
                    result["motor-on"] = (values.fillna(0) > 0.05).astype(int)
                    break
    if DEWPOINT not in result and any((role in result for role in LITERALS["_OAT_PLOT_ROLES"])):
        if DEWPOINT in frame and frame[DEWPOINT].notna().any():
            result[DEWPOINT] = frame[DEWPOINT]
    return cast(dict[str, pd.Series], result)
