"""Fifteen original, handwritten current-value source predicates (FC4 is procedural)."""

from collections.abc import Callable, Mapping
from ._codec import rss_threshold
from .arithmetic import add, sub, mul, div
from .trace import TraceRow
from .parameters import Parameters, fan_speed_threshold

Row = Mapping[str, float | None]
P = "discharge_air_static_pressure"
PS = "discharge_air_static_pressure_setpoint"
V = "supply_fan_speed_command"
M = "mixed_air_temperature"
R = "return_air_temperature"
OAT = "outdoor_air_intake_temperature"
S = "discharge_air_temperature"
SP = "discharge_air_temperature_setpoint"
D = "outdoor_air_intake_damper_position_command"
C = "cooling_valve_position_command"
H = "heating_valve_position_command"
EC = "cooling_coil_inlet_air_temperature"
LC = "cooling_coil_outlet_air_temperature"
EH = "heating_coil_inlet_air_temperature"
LH = "heating_coil_outlet_air_temperature"


def present(row: Row, *names: str) -> tuple[float, ...] | None:
    values = []
    for name in names:
        value = row.get(name)
        if value is None:
            return None
        values.append(value)
    return tuple(values)


def coalesced(row: Row, name: str) -> float:
    value = row.get(name)
    return (
        row.source_coalesce(name, value)
        if isinstance(row, TraceRow)
        else (0.0 if value is None else value)
    )


def fc1(row: Row, p: Parameters) -> bool:
    values = present(row, P, PS, V)
    if values is None:
        return False
    pressure, target, speed = values
    return pressure < sub(target, p.wire["eps_dsp"]) and speed >= fan_speed_threshold(p)


def fc2(row: Row, p: Parameters) -> bool:
    values = present(row, M, R, OAT)
    if values is None:
        return False
    mixed, returned, outdoor = values
    return add(mixed, p.wire["eps_mat"]) < min(
        sub(returned, p.wire["eps_rat"]), sub(outdoor, p.wire["eps_oat"])
    )


def fc3(row: Row, p: Parameters) -> bool:
    values = present(row, M, R, OAT)
    if values is None:
        return False
    mixed, returned, outdoor = values
    return sub(mixed, p.wire["eps_mat"]) > max(
        add(returned, p.wire["eps_rat"]), add(outdoor, p.wire["eps_oat"])
    )


def fc5(row: Row, p: Parameters) -> bool:
    values = present(row, S, M, H)
    if values is None:
        return False
    supply, mixed, heating = values
    return heating > p.wire["htg_on_min"] and add(supply, p.wire["eps_sat"]) <= add(
        sub(mixed, p.wire["eps_mat"]), p.wire["delta_supply_fan"]
    )


def fc6(row: Row, p: Parameters) -> bool:
    values = present(
        row, M, R, OAT, "supply_fan_command", "terminal_unit_discharge_air_total_volume_flow_rate"
    )
    if values is None:
        return False
    mixed, returned, outdoor, _command, total = values
    if total <= 0 or abs(sub(returned, outdoor)) < p.wire["oat_rat_delta_min"]:
        return False
    numerator, denominator = sub(mixed, returned), sub(outdoor, returned)
    target = div(p.wire["min_flow_design"], total)
    if denominator == 0:  # Exact NULLIF; SQL CASE ultimately returns false.
        return False
    return mul(abs(sub(div(numerator, denominator), target)), 100.0) > p.wire["eps_airflow"]


def fc7(row: Row, p: Parameters) -> bool:
    values = present(row, S, SP)
    if values is None:
        return False
    supply, target = values
    return supply < sub(target, p.wire["eps_sat"]) and coalesced(row, H) >= p.wire["htg_full_min"]


def economical(row: Row, p: Parameters) -> bool:
    return (
        coalesced(row, D) > p.wire["econ_min_pos"]
        and coalesced(row, C) < p.wire["clg_inactive_max"]
    )


def full_cooling(row: Row, p: Parameters) -> bool:
    return coalesced(row, C) > p.wire["clg_on_min"] and coalesced(row, D) > p.wire["econ_full_open"]


def outer_damper_regions(row: Row, p: Parameters) -> bool:
    damper = coalesced(row, D)
    return damper <= p.wire["econ_min_pos"] or damper > p.wire["econ_full_open"]


def fc8(row: Row, p: Parameters) -> bool:
    values = present(row, S, M)
    if values is None or not economical(row, p):
        return False
    supply, mixed = values
    return (
        abs(sub(sub(supply, p.wire["delta_supply_fan"]), mixed))
        > rss_threshold(p.wire["eps_sat"], p.wire["eps_mat"]).value
    )


def fc9(row: Row, p: Parameters) -> bool:
    values = present(row, OAT, SP)
    if values is None or not economical(row, p):
        return False
    outdoor, target = values
    return sub(outdoor, p.wire["eps_oat"]) > add(
        sub(target, p.wire["delta_supply_fan"]), p.wire["eps_sat"]
    )


def fc10(row: Row, p: Parameters) -> bool:
    values = present(row, M, OAT)
    if values is None or not full_cooling(row, p):
        return False
    mixed, outdoor = values
    return abs(sub(mixed, outdoor)) > rss_threshold(p.wire["eps_mat"], p.wire["eps_oat"]).value


def fc11(row: Row, p: Parameters) -> bool:
    values = present(row, OAT, SP)
    if values is None or not full_cooling(row, p):
        return False
    outdoor, target = values
    return add(outdoor, p.wire["eps_oat"]) < sub(
        sub(target, p.wire["delta_supply_fan"]), p.wire["eps_sat"]
    )


def fc12(row: Row, p: Parameters) -> bool:
    values = present(row, S, M)
    if values is None:
        return False
    supply, mixed = values
    return (
        coalesced(row, C) > p.wire["clg_on_min"]
        and sub(sub(supply, p.wire["eps_sat"]), p.wire["delta_supply_fan"])
        > add(mixed, p.wire["eps_mat"])
        and outer_damper_regions(row, p)
    )


def fc13(row: Row, p: Parameters) -> bool:
    values = present(row, S, SP)
    if values is None:
        return False
    supply, target = values
    return (
        coalesced(row, C) >= p.wire["clg_full_min"]
        and supply > add(target, p.wire["eps_sat"])
        and outer_damper_regions(row, p)
    )


def fc14(row: Row, p: Parameters) -> bool:
    values = present(row, EC, LC)
    if values is None:
        return False
    entering, leaving = values
    if not (
        coalesced(row, C) < p.wire["clg_inactive_max"]
        and (coalesced(row, D) > p.wire["econ_min_pos"] or coalesced(row, H) > p.wire["htg_on_min"])
    ):
        return False
    return (
        sub(entering, leaving)
        >= rss_threshold(p.wire["eps_ccet"], p.wire["eps_cclt"], p.wire["delta_supply_fan"]).value
    )


def fc15(row: Row, p: Parameters) -> bool:
    values = present(row, EH, LH, H)
    if values is None:
        return False
    entering, leaving, heating = values
    if heating > p.wire["htg_on_min"]:
        return False
    damper, cooling = coalesced(row, D), coalesced(row, C)
    region = (
        (damper > p.wire["econ_min_pos"] and cooling < p.wire["clg_inactive_max"])
        or (cooling > p.wire["clg_on_min"] and damper <= p.wire["econ_min_pos"])
        or (cooling > p.wire["clg_on_min"] and damper > p.wire["econ_full_open"])
    )
    return (
        region
        and sub(leaving, entering)
        >= rss_threshold(p.wire["eps_hcet"], p.wire["eps_hclt"], p.wire["delta_supply_fan"]).value
    )


PREDICATES: dict[str, Callable[[Row, Parameters], bool]] = {
    "FC1": fc1,
    "FC2": fc2,
    "FC3": fc3,
    "FC5": fc5,
    "FC6": fc6,
    "FC7": fc7,
    "FC8": fc8,
    "FC9": fc9,
    "FC10": fc10,
    "FC11": fc11,
    "FC12": fc12,
    "FC13-SAT-HIGH": fc13,
    "FC14": fc14,
    "FC15": fc15,
}
