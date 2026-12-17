"""Private exact16b quality data/order, including upstream name-normalization quirks.

Data witness: open_fdd/quality.py25–98. These are source assessment limits, not
new canonical role definitions, physical bindings or a source bug correction.
"""

BOUNDS = {
    "zone_air_temperature": (4.444444, 37.777778),
    "zone-temp": (4.444444, 37.777778),
    "discharge_air_temperature": (1.666667, 60.0),
    "supply-air-temp": (1.666667, 60.0),
    "mixed_air_temperature": (-6.666667, 54.444444),
    "return_air_temperature": (4.444444, 43.333333),
    "outdoor_air_intake_temperature": (-40.0, 54.444444),
    "supply_chilled_water_temperature": (0.0, 26.666667),
    "return_chilled_water_temperature": (0.0, 32.222222),
    "supply_hot_water_temperature": (15.555556, 104.444444),
    "return_hot_water_temperature": (10.0, 98.888889),
    "discharge_air_volume_flow_rate": (0.0, 9438.94),
    "supply-airflow": (0.0, 47194.7),
    "airflow": (0.0, 47194.7),
    "discharge_air_static_pressure": (-497.68, 1493.04),
    "chilled_water_pressure_delta": (0.0, 344737.85),
    "chilled_water_volume_flow_rate": (0.0, 1261.804),
    "water-flow": (0.0, 1261.804),
    "cooling_valve_position_command": (0.0, 100.0),
    "heating_valve_position_command": (0.0, 100.0),
    "economizer-damper": (0.0, 100.0),
    "oa-damper": (0.0, 100.0),
    "damper_position": (0.0, 100.0),
    "valve": (0.0, 100.0),
    "fan-power": (0.0, 500.0),
    "chiller_electric_power": (0.0, 5000.0),
    "pump-power": (0.0, 500.0),
    "elec-power": (0.0, 50000.0),
    "fan-current": (0.0, 500.0),
    "chiller_electric_current": (0.0, 2000.0),
    "pump-current": (0.0, 500.0),
    "fan-speed-feedback": (0.0, 100.0),
    "pump-speed-feedback": (0.0, 100.0),
}
STATUS = {
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "hw-pump-status",
    "chiller_operating_status",
    "compressor_operating_status",
    "boiler_operating_status",
    "occupancy_status",
    "occ-mode",
    "equipment-enable",
    "operating_mode_status",
}
COMMAND = {
    "supply_fan_command",
    "pump-cmd",
    "chilled_water_pump_command",
    "hw-pump-cmd",
    "cooling_tower_fan_command",
}
POSITION = {
    "cooling_valve_position_command",
    "heating_valve_position_command",
    "economizer-damper",
    "oa-damper",
    "damper_position",
    "valve",
    "fan-speed-feedback",
    "pump-speed-feedback",
}
SENTINELS = (999.0, 888.0, -999.0, 9999.0, -9999.0)
TEXT_STATUS = {
    "occupancy_status",
    "unoccupied",
    "occ",
    "unocc",
    "true",
    "false",
    "on",
    "off",
    "yes",
    "no",
}


def family(role: str) -> str:
    name = role.replace("_", "-").lower()
    if name in BOUNDS:
        return name
    for known in BOUNDS:
        if known in name:
            return known
    if name.endswith("-status") or name in STATUS:
        return "status"
    if name.endswith("-cmd") or name in COMMAND:
        return "command"
    return name
