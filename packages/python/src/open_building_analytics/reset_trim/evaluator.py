"""Private independent scalar evaluation of the fixed SQL screening profile."""

from collections import defaultdict
from collections.abc import Mapping
from typing import Any

from .admission import REQUEST_COUNT, Rejection, Row, admit
from .floatops import ExecutionRangeError, add, multiply, subtract
from .numeric import HOUR, PERCENT, ZERO, Numeric


def rendered(value: float) -> Numeric:
    text = str(int(value)) if float(value).is_integer() else repr(float(value))
    return Numeric.literal(text)


def elapsed(microseconds: int) -> int | float:
    if microseconds % 1_000_000 == 0:
        return microseconds // 1_000_000
    return microseconds / 1_000_000


def assess(row: Row, rule: str, controls: dict[str, int | float]) -> tuple[int, int]:
    values = row.values
    status = values.get("supply_fan_operating_status")
    fan = status if status is not None else values.get("supply_fan_command")
    run = values.get("operating_status")
    gate = controls["require_run_proof"] >= 0.5
    proven = run is not None and run > 0.05
    active = int((not gate or proven) and (rule == "TRIM-1" or fan is not None))
    if gate and not proven:
        return 0, active
    if rule == "RESET-1":
        if fan is None or fan <= 0.05:
            return 0, active
        sat = values.get("discharge_air_temperature_setpoint")
        oat = values.get("outdoor_air_intake_temperature")
        if sat is None or oat is None:
            return 0, active
        # SQL NUMERIC division precedes binary64 mixed-expression arithmetic.
        slope = float(rendered(controls["reset_slope"]).divide(Numeric(1000, 1)).text())
        deviation = subtract(oat, float(rendered(controls["reset_oat_ref"]).text()))
        product = multiply(slope, deviation)
        expected = add(float(rendered(controls["reset_sat_at_ref"]).text()), product)
        error = subtract(sat, expected)
        return int(abs(error) > float(rendered(controls["reset_err"]).text())), active
    if fan is not None and fan <= 0.05:
        return 0, active
    pressure = values.get("discharge_air_static_pressure")
    requests = values.get(REQUEST_COUNT)
    if pressure is None or requests is None:
        return 0, active
    raw = pressure > float(rendered(controls["duct_hi"]).text())
    raw = raw and requests <= float(rendered(controls["request_lo"]).text())
    return int(raw), active


def evaluate(request: Any) -> dict[str, Any]:
    rule, controls, rows = admit(request)
    partitions: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        partitions[row.equipment].append(row)
    timeline: list[Any] = [None] * len(rows)
    summaries = []
    confirm = rendered(controls["confirm_min"] * 60)
    # compare elapsed microseconds with exact rendered SQL NUMERIC confirmation.
    confirm_numerator = confirm.coefficient * 1_000_000
    confirm_denominator = 10**confirm.scale
    for equipment, partition in partitions.items():
        partition.sort(key=lambda row: row.instant)
        skip = controls["require_run_proof"] >= 0.5 and all(
            row.values.get("operating_status") is None for row in partition
        )
        if rule == "RESET-1":
            skip = skip or all(
                row.values.get("supply_fan_operating_status") is None
                and row.values.get("supply_fan_command") is None
                for row in partition
            )
        fault_sum, covered_sum, active_sum = ZERO, ZERO, ZERO
        prior_raw = None
        prior_gap = 0
        streak = 0
        for offset, row in enumerate(partition):
            raw, active = assess(row, rule, controls)
            dt = (
                partition[offset + 1].instant - row.instant if offset + 1 < len(partition) else None
            )
            gap = int(dt is not None and dt > 3_600_000_000)
            hold = dt if dt is not None and 0 < dt <= 3_600_000_000 else 0
            numeric_hold = Numeric(hold, 6) if hold else ZERO
            if raw != prior_raw or prior_gap:
                streak = 0
            streak += hold
            confirmed = int(raw == 1 and streak * confirm_denominator >= confirm_numerator)
            timeline[row.index] = {
                "equipment_id": equipment,
                "timestamp_utc": row.timestamp,
                "raw_fault": raw,
                "proof_active": active,
                "held_seconds": elapsed(hold),
                "gap_after": gap,
                "streak_elapsed": elapsed(streak),
                "confirmed": confirmed,
            }
            covered_sum = covered_sum.add(numeric_hold)
            fault_sum = fault_sum.add(numeric_hold if confirmed else ZERO)
            active_sum = active_sum.add(numeric_hold if active else ZERO)
            prior_raw, prior_gap = raw, gap
        summaries.append(
            {
                "equipment_id": equipment,
                "fault_hours": None if skip else fault_sum.divide(HOUR).text(),
                "covered_hours": "0.0" if skip else covered_sum.divide(HOUR).text(),
                "active_hours": "0.0" if skip else active_sum.divide(HOUR).text(),
                "fault_pct": None
                if skip
                else (
                    fault_sum.multiply(PERCENT).divide(active_sum).text()
                    if active_sum.coefficient
                    else "0.0"
                ),
            }
        )
    return {"timeline": timeline, "source_summary": summaries}


def evaluate_request(request: Mapping[str, Any]) -> dict[str, Any]:
    """Return a complete success or stable typed error envelope; no shared state.

    Elapsed values project exact microseconds to binary64 only at this boundary.
    Numeric summary values are always strings or None.
    """
    try:
        return evaluate(request)
    except ExecutionRangeError:
        return {
            "error": {"code": "source_execution_error", "path": "/history", "sqlstate": "22003"}
        }
    except Rejection as failure:
        return {"error": {"code": failure.code, "path": failure.path}}
