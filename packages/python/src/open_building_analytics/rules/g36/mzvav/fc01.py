"""Low duct pressure when the fan is near full load."""


def predicate(values, params):
    pressure = values["discharge_air_static_pressure"]
    setpoint = values["discharge_air_static_pressure_setpoint"]
    speed = values["supply_fan_speed_command"]
    return (
        pressure < setpoint - params["pressureError"]
        and speed >= params["fullLoadThreshold"] - params["fanSpeedError"]
    )
