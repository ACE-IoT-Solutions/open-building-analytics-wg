"""Actual Source Series/carriers selected for plots, without authored display coercion."""

import pandas as pd

STATUS = (
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "hw-pump-status",
    "compressor_operating_status",
    "chiller_operating_status",
)
COMMAND = (
    "supply_fan_command",
    "return_fan_command",
    "chilled_water_pump_command",
    "hw-pump-cmd",
    "pump-cmd",
    "cooling_tower_fan_command",
    "cooling_tower_fan_command",
)
TEMP_COMPANIONS = (
    "outdoor_air_intake_damper_position_command",
    "cooling_valve_position_command",
    "heating_valve_position_command",
    "terminal_unit_heating_valve_position_command",
)
PRESSURE_COMPANIONS = (
    "supply_fan_command",
    "return_fan_command",
    "chilled_water_pump_command",
    "hw-pump-cmd",
    "pump-cmd",
    "cooling_tower_fan_command",
    "cooling_tower_fan_command",
)


def is_temperature(role):
    spelling = role.lower()
    return (
        any(word in spelling for word in ("temp", "temperature", "dewpoint", "wetbulb"))
        or spelling.endswith("-temp")
        or spelling.endswith("-sp")
        and "temp" in spelling
    )


def is_pressure(role):
    return any(
        word in role.lower()
        for word in ("static-pressure", "pressure", "dp", "differential-pressure")
    )


def select(frame):
    output = {}
    for role in ("zone_air_temperature", "occupancy_status"):
        if role in frame.columns and frame[role].notna().any():
            output[role] = frame[role]
    temperature = any(is_temperature(role) for role in output)
    pressure = any(is_pressure(role) for role in output)
    if temperature and not pressure:
        output.pop("supply_fan_command", None)
        output.pop("return_fan_command", None)
        for role in TEMP_COMPANIONS:
            if role in frame.columns and frame[role].notna().any():
                output[role] = frame[role]
    if pressure:
        for role in PRESSURE_COMPANIONS:
            if role in frame.columns and frame[role].notna().any():
                output[role] = frame[role]
    if output and not any(role in output for role in STATUS):
        for role in STATUS:
            if role in frame.columns and frame[role].notna().any():
                output[role] = frame[role]
                break
        else:
            for role in COMMAND:
                if role in frame.columns and frame[role].notna().any():
                    numeric = pd.to_numeric(frame[role], errors="coerce").astype(float)
                    output["motor-on"] = (numeric.fillna(0) > 0.05).astype(int)
                    break
    if "weather_service_air_dew_point_temperature" not in output and any(
        role in output
        for role in ("outdoor_air_intake_temperature", "weather_service_air_temperature")
    ):
        role = "weather_service_air_dew_point_temperature"
        if role in frame.columns and frame[role].notna().any():
            output[role] = frame[role]
    return output
