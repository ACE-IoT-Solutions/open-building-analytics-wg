"""Handwritten fixed-source gates and batch accumulation, with exact held quantities."""

from bisect import bisect_right
from math import ceil, isfinite

from .primitives.clock import confirmation_reached
from .primitives.numeric import PgNumeric, numeric_sum
from .validation import (
    CONFIG,
    WEB,
    CandidateError,
    binding,
    history,
    parameters,
    weather_frame,
)

PROFILE = "openfdd-economizer-postgres-16b34032-v1"
DAMPER = "outdoor_air_intake_damper_position_command"
OAT = "outdoor_air_intake_temperature"
FAN_STATUS = "supply_fan_operating_status"
FAN_COMMAND = "supply_fan_command"
ZERO = PgNumeric.from_text("0.0")
HOUR = PgNumeric.from_text("3600.0")
HUNDRED = PgNumeric.from_text("100.0")


def arithmetic(value):
    if not isfinite(value):
        raise CandidateError(
            "source_execution_error", "SQLSTATE22003: float8 overflow", sqlstate="22003"
        )
    return value


def predicate(rule, r, p):
    """Only called after the preceding source CASE branches have passed."""
    damper, oat = r.get(DAMPER), r.get(OAT)
    if rule == 1:
        return (
            damper is not None
            and oat is not None
            and damper < p["econ1_damper_max"]
            and oat > p["econ1_oat_min"]
        )
    if rule == 2:
        return (
            damper is not None
            and oat is not None
            and oat > p["econ2_oat_hi"]
            and damper > p["econ2_damper"]
        )
    if rule == 3:
        db, dp, cool = r[WEB[0]], r[WEB[1]], r["cooling_valve_position_command"]
        return (
            all(v is not None for v in (db, dp, cool, damper))
            and db >= p["econ3_db_min"]
            and db < p["econ3_db_max"]
            and dp < p["econ3_dp_max"]
            and cool > p["clg_open_min"]
            and damper < p["econ3_damper_hi"]
        )
    if rule == 4:
        mat, rat = r["mixed_air_temperature"], r["return_air_temperature"]
        if any(v is None for v in (mat, rat, oat)):
            return False
        if abs(arithmetic(rat - oat)) <= p["oat_rat_delta_min"]:
            return False
        minimum = r["outdoor_air_intake_minimum"]
        if minimum is None or minimum < 0 or minimum > 100:
            threshold = p["oa_min_pct"]
        elif minimum == 0:
            threshold = None
        else:
            threshold = max(arithmetic(minimum - p["oa_min_margin_pct"]), 0.0)
        numerator = arithmetic(mat - rat)
        denominator = arithmetic(oat - rat)
        if denominator == 0:
            return False
        ratio = arithmetic(numerator / denominator)
        if ratio == 0 and numerator != 0:
            raise CandidateError(
                "source_execution_error", "SQLSTATE22003: float8 underflow", sqlstate="22003"
            )
        estimate = arithmetic(ratio * 100.0)
        # SQL evaluates the selected arithmetic before its nullable comparison.
        return threshold is not None and estimate < threshold
    if rule == 5:
        preheat = r["preheat_heating_coil_outlet_air_temperature"]
        target = r["discharge_air_temperature_setpoint"]
        heat = r["heating_valve_position_command"] or 0.0
        if any(v is None for v in (preheat, target, oat)) or heat <= p["htg_open_min"]:
            return False
        if oat > target:
            return arithmetic(preheat - oat) > p["preheat_over"]
        if oat < target:
            return arithmetic(preheat - target) > p["preheat_over"]
        return False
    return (
        r[WEB[0]] is not None
        and damper is not None
        and r[WEB[0]] < p["econ6_oat_max"]
        and damper > p["econ6_damper_max"]
    )


def fill_weather(ticks, columns, points):
    for role, reduced in zip(WEB, points):
        if role not in columns:
            continue
        sorted_ticks = sorted(reduced)
        for i, tick in enumerate(ticks):
            if columns[role][i] is not None:
                continue
            position = bisect_right(sorted_ticks, tick) - 1
            if position >= 0:
                reference = sorted_ticks[position]
                if tick - reference <= 1500_000000:
                    columns[role][i] = reduced[reference]


def summarize(raw, confirmed, holds, active, suppressed):
    count = len(raw)
    fault_values = [h if c else ZERO for h, c in zip(holds, confirmed)]
    active_values = [h if a else ZERO for h, a in zip(holds, active)]
    fault = numeric_sum(fault_values) or ZERO
    covered = numeric_sum(holds) or ZERO
    active_total = numeric_sum(active_values) or ZERO
    source = None
    if count:
        if suppressed:
            source = dict(faultHours=None, coveredHours="0.0", activeHours="0.0", faultPercent=None)
        else:
            percent = HUNDRED.mul(fault).div(active_total) if active_total.coefficient else ZERO
            source = dict(
                faultHours=fault.div(HOUR).text,
                coveredHours=covered.div(HOUR).text,
                activeHours=active_total.div(HOUR).text,
                faultPercent=percent.text,
            )
    if suppressed:
        fault = covered = active_total = ZERO
    if not count:
        status, reason = "not_assessed", "no_data"
    elif suppressed:
        status, reason = "not_assessed", "source_no_run_proof"
    elif active_total.coefficient <= 0:
        status, reason = "not_assessed", "no_active_time"
    else:
        status, reason = ("fault" if fault.coefficient > 0 else "pass"), None

    def seconds(value):
        return float(value.as_fraction())

    summary = dict(
        status=status,
        reason=reason,
        faultSeconds=seconds(fault),
        coveredSeconds=seconds(covered),
        activeSeconds=seconds(active_total),
    )
    return dict(
        profileId=PROFILE, raw=raw, confirmed=confirmed, summary=summary, sourceSummary=source
    )


def evaluate_candidate(canonical_id, frame, params=None, *, economizer_binding, weather=None):
    if not isinstance(canonical_id, str) or canonical_id not in CONFIG:
        raise CandidateError("unknown_rule", "Unknown fixed candidate rule", "/ruleId")
    config = CONFIG[canonical_id]
    rule = int(canonical_id[-1])
    p, timer = parameters(config, params)
    bound = binding(rule, config, economizer_binding, weather)
    ticks, columns = history(frame, bound, config)
    points = weather_frame(weather) if rule in (3, 6) else ({}, {})
    fill_weather(ticks, columns, points)
    require = p["require_run_proof"] >= 0.5
    startup_rows = max(1, ceil(600 / p["pollSeconds"]))
    raw, active = [], []
    consecutive = 0
    any_status, any_fan = False, False
    for index in range(len(ticks)):
        row = {key: values[index] for key, values in columns.items()}
        status = row["operating_status"]
        any_status |= status is not None
        fan = row[FAN_STATUS] if row[FAN_STATUS] is not None else row[FAN_COMMAND]
        any_fan |= fan is not None
        fan_on = fan is not None and fan > 0.05
        consecutive = consecutive + 1 if fan_on else 0
        proof = not require or (status is not None and status > 0.05)
        active.append(proof and (rule == 2 or fan is not None))
        eligible = proof and (rule == 2 or (fan_on and consecutive >= startup_rows))
        raw.append(bool(eligible and predicate(rule, row, p)))
    suppressed = (require and not any_status) or (rule != 2 and not any_fan)
    holds, confirmed = [], []
    elapsed, gap_before = 0, False
    for index, tick in enumerate(ticks):
        delta = ticks[index + 1] - tick if index + 1 < len(ticks) else 0
        gap_after = delta > 3600_000000
        held = delta if 0 < delta <= 3600_000000 else 0
        holds.append(PgNumeric(held, 6) if held else ZERO)
        if index == 0 or gap_before or raw[index] != raw[index - 1]:
            elapsed = 0
        elapsed += held
        confirmed.append(bool(raw[index] and confirmation_reached(elapsed, timer)))
        gap_before = gap_after
    return summarize(raw, confirmed, holds, active, suppressed)
