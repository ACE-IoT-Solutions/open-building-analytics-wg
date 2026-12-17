"""Handwritten CHW-1 SQL-primary group fold; no generated or upstream evaluator."""

from math import isfinite

from ..openfdd_profile._codec import (
    PgNumeric,
    confirmation_reached,
    forward_intervals,
    numeric_sum,
)
from .errors import Chw1Error

PROOF = (
    ("pump_operating_status", 0.05),
    ("chiller_operating_status", 0.05),
    ("chiller_electric_current", 0.5),
    ("chiller_electric_power", 0.5),
    ("chilled_water_volume_flow_rate", 0.0630902),
    ("chilled_water_pump_command", 0.5),
    ("operating_status", 0.05),
)
ZERO = PgNumeric(0, 1)
HOUR = PgNumeric(36000, 1)
HUNDRED = PgNumeric(1000, 1)


def proof(cells):
    for role, bound in PROOF:
        value = cells[role]
        if value is not None:
            return value > bound
    return None


def raw(cells, physical, started, selected):
    status = cells["operating_status"]
    if selected.require >= 0.5 and (status is None or status <= 0.05):
        return False
    supply = cells["supply_chilled_water_temperature"]
    returned = cells["return_chilled_water_temperature"]
    if supply is None or returned is None or physical is not True or not started:
        return False
    difference = returned - supply
    if not isfinite(difference):
        raise Chw1Error("source_execution_error", "", "Source float8 subtraction overflow", "22003")
    return difference < selected.minimum


def group(identity, rows, selected):
    intervals = forward_intervals([row.tick for row in rows])
    flags, active = [], []
    consecutive = 0
    for row in rows:
        physical = proof(row.cells)
        consecutive = consecutive + 1 if physical is True else 0
        flags.append(raw(row.cells, physical, consecutive >= selected.startup_rows, selected))
        status = row.cells["operating_status"]
        active.append(selected.require < 0.5 or (status is not None and status > 0.05))
    confirmed, elapsed = [], 0
    for i, (flag, (held, _)) in enumerate(zip(flags, intervals, strict=True)):
        if i == 0 or flag != flags[i - 1] or intervals[i - 1][1]:
            elapsed = 0
        elapsed += held
        confirmed.append(flag and confirmation_reached(elapsed, selected.confirmation))
    # SQL's correlated equality never matches NULL equipment to its own rp group.
    skipped = (
        identity is not None
        and selected.require >= 0.5
        and not any(row.cells["operating_status"] is not None for row in rows)
    )
    if skipped:
        return {
            "equipment_id": identity,
            "fault_hours": None,
            "covered_hours": ZERO.text,
            "active_hours": ZERO.text,
            "fault_pct": None,
        }
    held_values = [PgNumeric(ticks, 6) if ticks else ZERO for ticks, _ in intervals]
    coverage = numeric_sum(held_values)
    activity = numeric_sum(v if on else ZERO for v, on in zip(held_values, active, strict=True))
    fault = numeric_sum(v if on else ZERO for v, on in zip(held_values, confirmed, strict=True))
    assert coverage is not None and activity is not None and fault is not None
    return {
        "equipment_id": identity,
        "fault_hours": fault.div(HOUR).text,
        "covered_hours": coverage.div(HOUR).text,
        "active_hours": activity.div(HOUR).text,
        "fault_pct": HUNDRED.mul(fault).div(activity).text if activity.coefficient else ZERO.text,
    }
