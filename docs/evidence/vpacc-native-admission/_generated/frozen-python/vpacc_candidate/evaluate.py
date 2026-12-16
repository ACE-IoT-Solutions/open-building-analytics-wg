"""Independent handwritten full-batch chart and held-interval accounting."""

import math
from typing import Any

import numpy as np

from .admission import POLICY, admit, number
from .frames import STEP, prepare

ARRAYS = [
    "error",
    "normalizedScore",
    "upperCusum",
    "lowerCusum",
    "rowReason",
    "resetReasons",
    "occupiedState",
    "occupiedElapsedMicroseconds",
    "upperCrossing",
    "lowerCrossing",
]


def empty(reason, status) -> dict[str, Any]:
    diagnostics: dict[str, Any] = {key: [] for key in ARRAYS}
    diagnostics.update(
        diagnosticsVersion="oba-vpacc-diagnostics-v1",
        upperPeak=0.0,
        lowerPeak=0.0,
        upperCrossingCount=0,
        lowerCrossingCount=0,
        unknownOccupancySeconds=0.0,
        validSampleCount=0,
    )
    return {
        "policyId": POLICY,
        "raw": [],
        "confirmed": [],
        "diagnostics": diagnostics,
        "summary": {
            "status": status,
            "reason": reason,
            "faultSeconds": 0.0,
            "coveredSeconds": 0.0,
            "activeSeconds": 0.0,
        },
    }


def occupancy(cell, kind):
    if kind == "boolean":
        return bool(cell) if isinstance(cell, (bool, np.bool_)) else None
    v = number(cell)
    return bool(v) if v is not None and v in (0.0, 1.0) else None


def error_signal(channel, row):
    """Finite current facts or branch reason, without evaluating unused cells."""
    if channel == "vpacc.reheat-differential":
        command = number(row["reheatCommand"])
        if command is None:
            return None, "missing_required_input"
        if not 0 <= command <= 100:
            return None, "input_ineligible"
        if command > 0:
            return 0.0, "commanded_open_reset"
        a, b = number(row["downstreamTemperature"]), number(row["upstreamTemperature"])
    elif channel == "vpacc.airflow":
        a, b = number(row["flow"]), number(row["flowSetpoint"])
    else:
        z, h, c = (
            number(row[key]) for key in ["zoneTemperature", "heatingSetpoint", "coolingSetpoint"]
        )
        if z is None or h is None or c is None:
            return None, "missing_required_input"
        if h > c:
            return None, "input_ineligible"
        if h <= z <= c:
            return 0.0, None
        a, b = z, c if z > c else h
    if a is None or b is None:
        return None, "missing_required_input"
    x = a - b
    return (x, None) if math.isfinite(x) else (None, "arithmetic_unavailable")


def chart_update(x, upper, lower, calibration):
    shifted = x - calibration["mu"]
    if not math.isfinite(shifted):
        return None, None
    score = shifted / calibration["sigma"]
    if not math.isfinite(score):
        return None, None
    u1 = upper + score
    u2 = u1 - calibration["kPlus"]
    l1 = lower + score
    l2 = l1 + calibration["kMinus"]
    if not all(math.isfinite(v) for v in [u1, u2, l1, l2]):
        return score, None
    return score, (u2 if u2 > 0 else 0.0, l2 if l2 < 0 else 0.0)


def run(channel, frame, params, binding, *, wire):
    cfg, floor, calibration = admit(channel, params, binding)
    if calibration is None:
        return empty("structural_unavailable", "not_applicable")
    ticks, columns = prepare(frame, cfg, binding["hardwareId"], wire=wire)
    result = empty("no_data", "not_assessed")
    if not ticks:
        return result
    d = result["diagnostics"]
    upper = lower = 0.0
    previous_upper = previous_lower = False
    onset = None
    held = {"active": 0, "covered": 0, "fault": 0, "unoccupied": 0, "unknown": 0}
    unresolved = set()
    for i, tick in enumerate(ticks):
        resets = []
        if i and tick - ticks[i - 1] != STEP:
            resets.append("clock_gap")
            onset = None
            upper = lower = 0.0
            previous_upper = previous_lower = False
        occupied = occupancy(columns["occupied"][i], binding["occupancyEncoding"]["kind"])
        error = score = raw = reason = elapsed = None
        ucross = lcross = False
        if occupied is None:
            state, reason = "unknown", "unknown_occupancy"
            onset = None
        elif not occupied:
            state, reason = "unoccupied", "unoccupied"
            onset = None
        else:
            if onset is None:
                onset = tick
            elapsed = str(tick - onset)
            if tick - onset < 3_600_000_000:
                state, reason = "warmup", "occupied_warmup"
            else:
                state = "ready"
                error, reason = error_signal(channel, {k: v[i] for k, v in columns.items()})
                if reason == "commanded_open_reset":
                    resets.append(reason)
                    reason, raw = None, False
                    upper = lower = 0.0
                    previous_upper = previous_lower = False
                elif reason is None:
                    score, update = chart_update(error, upper, lower, calibration)
                    if update is None:
                        reason = "arithmetic_unavailable"
                    else:
                        upper, lower = update
                        uhit = upper > calibration["hPlus"]
                        lhit = lower < -calibration["hMinus"]
                        raw = uhit or lhit
                        ucross, lcross = uhit and not previous_upper, lhit and not previous_lower
                        previous_upper, previous_lower = uhit, lhit
                        d["upperPeak"] = max(d["upperPeak"], upper)
                        d["lowerPeak"] = min(d["lowerPeak"], lower)
        if reason is not None:
            resets.append(reason)
            upper = lower = 0.0
            previous_upper = previous_lower = False
        values = [error, score, upper, lower, reason, resets, state, elapsed, ucross, lcross]
        for key, value in zip(ARRAYS, values):
            d[key].append(value)
        result["raw"].append(raw)
        result["confirmed"].append(raw)
        d["validSampleCount"] += int(raw is not None)
        d["upperCrossingCount"] += int(ucross)
        d["lowerCrossingCount"] += int(lcross)
        if i + 1 < len(ticks) and ticks[i + 1] - tick == STEP:
            if occupied is True:
                held["active"] += STEP
            elif occupied is False:
                held["unoccupied"] += STEP
            else:
                held["unknown"] += STEP
            if raw is not None:
                held["covered"] += STEP
                if raw:
                    held["fault"] += STEP
            elif reason is not None:
                unresolved.add(reason)
    d["unknownOccupancySeconds"] = held["unknown"] / 1_000_000
    summary = result["summary"]
    for key in ["active", "covered", "fault"]:
        summary[key + "Seconds"] = held[key] / 1_000_000
    if held["fault"]:
        status, reason = "fault", None
    elif held["covered"]:
        status, reason = (
            ("pass", None)
            if held["covered"] / held["active"] >= floor
            else ("not_assessed", "insufficient_coverage")
        )
    else:
        reason = next(
            (
                r
                for r in [
                    "unknown_occupancy",
                    "arithmetic_unavailable",
                    "missing_required_input",
                    "input_ineligible",
                    "occupied_warmup",
                ]
                if r in unresolved
            ),
            None,
        )
        if reason:
            status = "not_assessed"
        elif held["active"]:
            status, reason = "not_assessed", "no_coverage"
        elif held["unoccupied"]:
            status, reason = "not_applicable", "unoccupied"
        else:
            status, reason = "not_assessed", "no_active_time"
    summary.update(status=status, reason=reason)
    return result


def evaluate_candidate(canonical_id, frame, params=None, *, vpacc_binding):
    return run(canonical_id, frame, params, vpacc_binding, wire=False)


def evaluate_wire(rule_id, frame, params=None, *, vpacc_binding):
    return run(rule_id, frame, params, vpacc_binding, wire=True)
