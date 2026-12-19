"""Required-role-first Source plots, independent of the raw predicate roles."""

from ..zone_shared.quality import LITERALS
from ..zone_shared.typing_helpers import numeric
from . import display


def selected(frame, required):
    result = {
        role: frame[role]
        for role in required
        if role in frame.columns and frame[role].notna().any()
    }
    has_temp = any(
        any(token in role.lower() for token in LITERALS["_TEMP_PLOT_MARKERS"])
        or role.lower().endswith("-temp")
        or (role.lower().endswith("-sp") and "temp" in role.lower())
        for role in result
    )
    has_pressure = any(
        any(token in role.lower() for token in LITERALS["_PRESSURE_PLOT_MARKERS"])
        for role in result
    )
    if has_temp and not has_pressure:
        result.pop("supply_fan_command", None)
        result.pop("return_fan_command", None)
        for role in LITERALS["_TEMP_PCT_COMPANIONS"]:
            if role in frame.columns and frame[role].notna().any():
                result[role] = frame[role]
    if has_pressure:
        for role in LITERALS["_PRESSURE_PCT_COMPANIONS"]:
            if role in frame.columns and frame[role].notna().any():
                result[role] = frame[role]
    if result and not any(role in result for role in LITERALS["_STATUS_BOOL_ROLES"]):
        for role in LITERALS["_STATUS_BOOL_ROLES"]:
            if role in frame.columns and frame[role].notna().any():
                result[role] = display.signal(frame[role], role)
                break
        else:
            for role in LITERALS["_STATUS_CMD_FALLBACKS"]:
                if role in frame.columns and frame[role].notna().any():
                    result["motor-on"] = display.indicator(
                        (numeric(frame[role]).astype(float).fillna(0) > 0.05).astype(float)
                    )
                    break
    dewpoint = "weather_service_air_dew_point_temperature"
    if dewpoint not in result and any(role in result for role in LITERALS["_OAT_PLOT_ROLES"]):
        if dewpoint in frame.columns and frame[dewpoint].notna().any():
            result[dewpoint] = frame[dewpoint]
    return result
