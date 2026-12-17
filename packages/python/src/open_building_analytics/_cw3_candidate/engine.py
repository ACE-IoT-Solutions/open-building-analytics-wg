"""Native source-order proof, predicates, startup and exact aggregate fold."""

from dataclasses import dataclass
from math import isfinite
from ..openfdd_profile._codec import PgNumeric, confirmation_reached, forward_intervals, numeric_sum
from .parameters import CwError, Parameters, finite, prepare


@dataclass(frozen=True)
class Row:
    source: str | None
    tick: int
    cells: tuple[float | None, ...]


ZERO = PgNumeric(0, 1)
HOUR = PgNumeric(36000, 1)
HUNDRED = PgNumeric(1000, 1)


def proof(cells):
    for i, threshold in [(3, 0.05), (4, 0.05), (5, 0.0630902), (6, 0.5)]:
        if cells[i] is not None:
            return cells[i] > threshold
    return None


def raw(row: Row, physical, started: bool, p: Parameters) -> bool:
    water, wet, fan, *_, status = row.cells
    if p.values["require_run_proof"] >= 0.5 and (status is None or status <= 0.05):
        return False
    if physical is False or water is None or wet is None:
        return False
    if p.rule == "CW-OPT-1":
        if not started:
            return False
        return water < (wet + p.values["cw_approach"]) - p.values["cw_slack"]
    if fan is None or fan < 0.5:
        return False
    if p.rule == "CW-FAN-1":
        return water > (wet + p.values["cw_approach"]) + p.values["excess_beyond_approach"]
    difference = water - wet
    if not isfinite(difference):
        raise CwError("source_execution_error", "Source float8 subtraction overflow", "22003")
    return difference > p.values["approach_max"]


def group(identity, rows: list[Row], p: Parameters) -> dict:
    intervals = forward_intervals([row.tick for row in rows])
    flags, active = [], []
    consecutive = 0
    for row in rows:
        physical = proof(row.cells)
        status = row.cells[7]
        on = physical if physical is not None else status is not None and status > 0.05
        consecutive = consecutive + 1 if on else 0
        flags.append(raw(row, physical, consecutive >= p.startup, p))
        active.append(p.values["require_run_proof"] < 0.5 or (status is not None and status > 0.05))
    elapsed = 0
    confirmed = []
    for i, (flag, (held, _)) in enumerate(zip(flags, intervals, strict=True)):
        if i == 0 or flag != flags[i - 1] or intervals[i - 1][1]:
            elapsed = 0
        elapsed += held
        confirmed.append(flag and confirmation_reached(elapsed, p.confirmation))
    skipped = (
        identity is not None
        and p.values["require_run_proof"] >= 0.5
        and not any(row.cells[7] is not None for row in rows)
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
    activity = numeric_sum(
        value if on else ZERO for value, on in zip(held_values, active, strict=True)
    )
    fault = numeric_sum(
        value if on else ZERO for value, on in zip(held_values, confirmed, strict=True)
    )
    assert coverage is not None and activity is not None and fault is not None
    return {
        "equipment_id": identity,
        "fault_hours": fault.div(HOUR).text,
        "covered_hours": coverage.div(HOUR).text,
        "active_hours": activity.div(HOUR).text,
        "fault_pct": HUNDRED.mul(fault).div(activity).text if activity.coefficient else ZERO.text,
    }


def evaluate(
    rule: str, rows: list[Row], poll_seconds: object = 300.0, overrides: object = None
) -> list[dict]:
    """Typed source-unit microsecond rows; not a public transport or admission API."""
    p = prepare(rule, poll_seconds, {} if overrides is None else overrides)
    groups: dict[str | None, list[Row]] = {}
    seen = set()
    for row in rows:
        if (
            type(row) is not Row
            or (row.source is not None and type(row.source) is not str)
            or type(row.tick) is not int
            or len(row.cells) != 8
        ):
            raise CwError("invalid_input", "Exact typed source row required")
        if row.source is not None and any(0xD800 <= ord(char) <= 0xDFFF for char in row.source):
            raise CwError("invalid_input", "Unicode scalar source key required")
        if row.source is not None and "\x00" in row.source:
            raise CwError("invalid_input", "PostgreSQL text cannot contain NUL")
        if (row.source, row.tick) in seen:
            raise CwError("invalid_input", "Source clocks must be unique per equipment")
        seen.add((row.source, row.tick))
        admitted = Row(
            row.source,
            row.tick,
            tuple(None if value is None else finite(value) for value in row.cells),
        )
        groups.setdefault(row.source, []).append(admitted)
    return [
        group(identity, sorted(items, key=lambda row: row.tick), p)
        for identity, items in sorted(
            groups.items(), key=lambda pair: (pair[0] is not None, pair[0] or "")
        )
    ]
