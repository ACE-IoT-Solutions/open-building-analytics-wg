"""High supply-air mean despite a current full cooling-valve command."""

from ....core.operands import Operands


def predicate(values: Operands, params) -> bool | None:
    command = values.current["cooling_valve_position_command"]
    if not 0 <= command <= 100:
        return None
    return (
        values.processed["discharge_air_temperature"]
        > values.current["discharge_air_temperature_setpoint"] + params["supplyAirError"]
        and command >= params["fullCoolingCommand"]
    )
