"""Six handwritten current-row PostgreSQL CASE paths; no AST or SQL execution."""

import math
from .contracts import ScreeningError


def finite(value: float) -> float:
    if not math.isfinite(value):
        raise ScreeningError(
            "source_execution_error", "Source float8 arithmetic overflow", sqlstate="22003"
        )
    return value


def fan_on(row: dict) -> bool | None:
    value = row.get("supply_fan_operating_status")
    if value is None:
        value = row.get("supply_fan_command")
    return None if value is None else value > 0.05


def raw_fault(rule_id: str, row: dict, params: dict, fan: bool | None, startup: bool) -> bool:
    if rule_id == "openfdd.cmd-1":
        command, status = row["supply_fan_command"], row["supply_fan_operating_status"]
        return command is not None and status is not None and ((command > 0.05) != (status > 0.05))
    if rule_id == "openfdd.ahu-ducthi":
        pressure = row["discharge_air_static_pressure"]
        target = row["discharge_air_static_pressure_setpoint"]
        if pressure is None or target is None or fan is False:
            return False
        if fan is None and not abs(pressure) > params["pressureOnMinimum"]:
            return False
        return pressure > finite(target + params["ductHighMargin"])
    # These four source CASE gates precede all thermal/command arithmetic.
    proof = row.get("operating_status")
    if params["requireRunProof"] >= 0.5 and (proof is None or proof <= 0.05):
        return False
    if fan is not True:
        return False
    if rule_id == "openfdd.ahu-satdev":
        if not startup:
            return False
        supply, target = row["discharge_air_temperature"], row["discharge_air_temperature_setpoint"]
        return (
            supply is not None
            and target is not None
            and abs(finite(supply - target)) > params["satDeviation"]
        )
    if rule_id == "openfdd.ahu-simul":
        heating, cooling = (
            row["heating_valve_position_command"],
            row["cooling_valve_position_command"],
        )
        return (
            heating is not None
            and cooling is not None
            and heating > params["valveOpenPercent"]
            and cooling > params["valveOpenPercent"]
        )
    if rule_id == "openfdd.dmp-1":
        command = row["outdoor_air_intake_damper_position_command"]
        outdoor, mixed = row["outdoor_air_intake_temperature"], row["mixed_air_temperature"]
        return (
            command is not None
            and outdoor is not None
            and mixed is not None
            and command <= 5.0
            and abs(finite(mixed - outdoor)) < params["leakDelta"]
        )
    if rule_id == "openfdd.vlv-1":
        command, supply = row["cooling_valve_position_command"], row["discharge_air_temperature"]
        if command is None or supply is None or command > 5.0:
            return False
        target, mixed = row["discharge_air_temperature_setpoint"], row["mixed_air_temperature"]
        return (
            target is not None and supply < finite(target - params["supplyTemperatureError"])
        ) or (mixed is not None and supply < finite(mixed - params["mixedTemperatureDelta"]))
    raise AssertionError("Fixed rule ID was not dispatched")
