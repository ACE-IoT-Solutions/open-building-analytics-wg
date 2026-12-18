"""Unchanged ordinary SQL teaching query paths and role/parameter names."""

RULES = {
    "g36.mzvav.fc01": "g36/mzvav/fc01",
    "g36.mzvav.fc02": "g36/mzvav/fc02",
    "g36.mzvav.fc03": "g36/mzvav/fc03",
    "g36.mzvav.fc04": "g36/mzvav/fc04",
    "g36.mzvav.fc05": "g36/mzvav/fc05",
    "g36.mzvav.fc06": "g36/mzvav/fc06",
    "g36.mzvav.fc07": "g36/mzvav/fc07",
    "g36.mzvav.fc08": "g36/mzvav/fc08",
    "g36.mzvav.fc09": "g36/mzvav/fc09",
    "g36.mzvav.fc10": "g36/mzvav/fc10",
    "g36.mzvav.fc11": "g36/mzvav/fc11",
    "g36.mzvav.fc12": "g36/mzvav/fc12",
    "g36.mzvav.fc13": "g36/mzvav/fc13",
    "g36.mzvav.fc14": "g36/mzvav/fc14",
    "g36.mzvav.fc15": "g36/mzvav/fc15",
    "oba.sensor.flatline": "oba/sensor/flatline",
}

ROLES = [
    "supply_fan_operating_status",
    "discharge_air_static_pressure",
    "discharge_air_static_pressure_setpoint",
    "supply_fan_speed_command",
    "operating_state",
    "sensor_value",
    "zone_group_mode_last_changed_at",
]

PARAMETERS = [
    "maxGapSeconds",
    "holdoffSeconds",
    "confirmationSeconds",
    "coverageFloor",
    "smoothingSeconds",
    "pressureError",
    "fullLoadThreshold",
    "fanSpeedError",
    "windowSeconds",
    "maxTransitions",
    "rangeTolerance",
    "modeDelaySeconds",
    "testModeStartedAt",
    "testModeDurationSeconds",
]
