"""Native elapsed SCHED screens from pinned MIT source SELECTs."""

import itertools
from typing import Any
from decimal import Decimal as D

from .pg_numeric import divide_decimal
from .pg_scalars import try_double

STATUS = [
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "chiller_operating_status",
    "compressor_operating_status",
]
MOTOR = STATUS + [
    "supply_fan_command",
    "chilled_water_pump_command",
    "condenser_water_pump_command",
    "cooling_tower_fan_command",
]
ALWAYS = STATUS + [
    "chiller_electric_current",
    "cooling_tower_fan_command",
    "supply_fan_command",
    "chilled_water_pump_command",
]


def unoccupied(v):
    if v is None:
        return False
    s = v.strip(" ")
    if s.lower() in ["unoccupied", "unocc", "off", "false", "night", "standby", "setback", "no"]:
        return True
    f = try_double(s)
    return f is not None and f <= 0.05


def proof(cols, roles):
    result = []
    for i in range(len(next(iter(cols.values())))):
        bit = None
        for role in roles:
            v = cols[role][i]
            if v is not None:
                threshold = (
                    0.5 if role.endswith("_command") and role != "supply_fan_command" else 0.05
                )
                bit = v > threshold
                break
        result.append(bit)
    return result


def physical(times):
    deltas = [D(b - a).scaleb(-6) for a, b in itertools.pairwise(times)] + [D("0.0")]
    return deltas, [v if 0 < v <= 3600 else D("0.0") for v in deltas]


def confirmed(raw, held, delta, threshold):
    elapsed = D(0)
    result = []
    for i, bit in enumerate(raw):
        if i == 0 or raw[i - 1] != bit or delta[i - 1] > 3600:
            elapsed = D(0)
        elapsed += held[i]
        result.append(bool(bit and elapsed >= threshold))
    return result


def totals(counted, conf) -> dict[str, Any]:
    covered = sum(counted, D(0))
    fault = sum((v for v, bit in zip(counted, conf) if bit), D(0))
    return {
        "fault_hours": float(divide_decimal(fault, D("3600.0"))),
        "covered_hours": float(divide_decimal(covered, D("3600.0"))),
        "fault_pct": float(divide_decimal(D("100.0") * fault, covered)) if covered else None,
    }


def evaluate(rule, times, c, p):
    delta, held = physical(times)
    n = len(times)
    summary = {}
    if rule == "SCHED-1":
        raw = [
            bool(
                c["occupancy_status"][i] is not None
                and c["supply_fan_operating_status"][i] is not None
                and c["supply_fan_operating_status"][i] > 0.05
                and unoccupied(c["occupancy_status"][i])
                and (
                    c["zone_air_temperature"][i] is None
                    or float(p["comfort_low"])
                    <= c["zone_air_temperature"][i]
                    <= float(p["comfort_high"])
                )
            )
            for i in range(n)
        ]
        counted = held[:]
        streak_hold = held
    elif rule == "SCHED-MOTOR-OFFHRS":
        bits = proof(c, MOTOR)
        assessed = [
            bits[i] is not None
            and c["occupancy_status"][i] is not None
            and c["zone_satisfied_fraction"][i] is not None
            for i in range(n)
        ]
        limit = float(D("100.0") * p["zone_sat_fraction"] - D("1e-9"))
        raw = [
            bool(
                assessed[i]
                and bits[i]
                and unoccupied(c["occupancy_status"][i])
                and c["zone_satisfied_fraction"][i] >= limit
            )
            for i in range(n)
        ]
        counted = [h if a else D(0) for h, a in zip(held, assessed)]
        streak_hold = held
    else:
        bits = proof(c, ALWAYS)
        counted = [h if b is not None else D(0) for h, b in zip(held, bits)]
        on = sum((h for h, b in zip(counted, bits) if b is True), D(0))
        off = sum((h for h, b in zip(counted, bits) if b is False), D(0))
        window = D(times[-1] - times[0]).scaleb(-6)
        assessment = (
            "no_proof"
            if on + off <= 0
            else "insufficient_proof"
            if on + off < D(".9") * max(window, D(86400))
            else "assessed"
        )
        qualifies = (
            assessment == "assessed"
            and divide_decimal(D("100.0") * on, on + off) >= p["always_on_pct"]
        )
        raw = [bool(qualifies and b) for b in bits]
        streak_hold = counted
        summary: dict[str, Any] = {
            "window_hours": float(divide_decimal(window, D("3600.0"))),
            "proven_on_hours": float(divide_decimal(on, D("3600.0"))),
            "proven_off_hours": float(divide_decimal(off, D("3600.0"))),
            "unknown_hours": float(divide_decimal(max(window - on - off, D("0.0")), D("3600.0"))),
            "assessment": assessment,
        }
    conf = confirmed(raw, streak_hold, delta, p["confirm_seconds"])
    summary.update(totals(counted, conf))
    if rule == "SCHED-247" and summary["assessment"] != "assessed":
        summary.update(fault_hours=None, fault_pct=None)
    return summary, raw, conf, held, counted
