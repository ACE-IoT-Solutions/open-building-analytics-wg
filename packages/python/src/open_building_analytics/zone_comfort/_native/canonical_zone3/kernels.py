"""Fixed native direct-SI comparisons; no ppm/percent verdict roundtrip."""

from ..pandas_zone3.occupancy import occupied
from .numeric import column


def co2_high(frame, parameters, poll):
    value = column(frame, "zone_air_co2")
    active, _ = occupied(frame, parameters)
    return value.notna() & (value > parameters["co2_high_ratio"]) & active


def relative_humidity(frame, parameters, poll):
    zone = column(frame, "zone_air_relative_humidity")
    value = zone.where(zone.notna(), column(frame, "return_air_relative_humidity"))
    status = column(frame, "supply_fan_operating_status")
    command = column(frame, "supply_fan_command")
    on = (status > 0.05).where(status.notna(), command > 0.05)
    judged = zone.notna() | on.fillna(False).astype(bool)
    active, _ = occupied(frame, parameters)
    return (
        value.notna()
        & judged
        & ((value < parameters["rh_low_ratio"]) | (value > parameters["rh_high_ratio"]))
        & active
    )


def temperature_setpoints(frame, parameters, poll):
    value = column(frame, "zone_air_temperature")
    effective = column(frame, "zone_air_temperature_setpoint")
    high = column(frame, "zone_cooling_air_temperature_setpoint")
    low = column(frame, "zone_heating_air_temperature_setpoint")
    high = high.where(high.notna(), effective)
    low = low.where(low.notna(), effective)
    active, _ = occupied(frame, parameters)
    return (
        value.notna()
        & ((value > high + parameters["temp_tol"]) | (value < low - parameters["temp_tol"]))
        & active
    )
