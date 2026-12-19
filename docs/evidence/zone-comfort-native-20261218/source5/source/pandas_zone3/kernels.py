"""Three handwritten raw pandas predicates, in exact original Source units.

Not complete rule envelopes, bindings, SI conversion, confirmation or admission.
The poll argument is intentionally unused by these raw source predicates.
"""

from .numeric import fraction_command, numeric_column, parameter
from .occupancy import occupied

FAN_ON_MIN = 0.05


def co2_high(frame, parameters, poll):
    co2 = numeric_column(frame, "zone_air_co2")
    mask, _source = occupied(frame, parameters)
    return co2.notna() & (co2 > parameter(parameters, "co2_high_ppm", 1000.0)) & mask


def relative_humidity(frame, parameters, poll):
    zone = numeric_column(frame, "zone_air_relative_humidity")
    humidity = zone.where(zone.notna(), numeric_column(frame, "return_air_relative_humidity"))
    status = numeric_column(frame, "supply_fan_operating_status")
    command = (
        fraction_command(frame["supply_fan_command"])
        if "supply_fan_command" in frame.columns
        else status * float("nan")
    )
    fan = (status > FAN_ON_MIN).where(status.notna(), command > FAN_ON_MIN)
    judged = zone.notna() | fan.fillna(False).astype(bool)
    mask, _source = occupied(frame, parameters)
    return (
        humidity.notna()
        & judged
        & (
            (humidity < parameter(parameters, "rh_lo", 30.0))
            | (humidity > parameter(parameters, "rh_hi", 60.0))
        )
        & mask
    )


def temperature_setpoints(frame, parameters, poll):
    tolerance = parameter(parameters, "temp_tol", 2.777778)
    temperature = numeric_column(frame, "zone_air_temperature")
    single = numeric_column(frame, "zone_air_temperature_setpoint")
    high = numeric_column(frame, "zone_cooling_air_temperature_setpoint")
    low = numeric_column(frame, "zone_heating_air_temperature_setpoint")
    high = high.where(high.notna(), single)
    low = low.where(low.notna(), single)
    mask, _source = occupied(frame, parameters)
    return (
        temperature.notna()
        & ((temperature > high + tolerance) | (temperature < low - tolerance))
        & mask
    )
