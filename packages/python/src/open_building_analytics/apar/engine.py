"""Batch APAR concurrent clocks, independent EWMA banks and duration accounting."""

from collections import deque

from .binding import input_rows, resolve
from .context import classify_context, scalar
from .predicates import MODES, ROLES, SIGNALS, checked, predicate

DIAGNOSTICS = {
    "S": "averagedSupplyAirTemperature",
    "SP": "averagedSupplyAirTemperatureSetpoint",
    "M": "averagedMixedAirTemperature",
    "R": "averagedReturnAirTemperature",
    "O": "averagedOutdoorAirTemperature",
    "h": "averagedHeatingCommand",
    "c": "averagedCoolingCommand",
    "d": "averagedMixingCommand",
}
REASONS = (
    "unrepresentable_arithmetic",
    "unknown_context",
    "missing_required_input",
    "input_ineligible",
    "occupancy_delay",
    "mode_delay",
    "transition_window_warmup",
    "no_coverage",
)


def endpoint(owner, row):
    source = owner.get("minimumMixingCommand", {})
    return (
        scalar(source.get("constant"))
        if "constant" in source
        else scalar(row.get(source.get("column")))
    )


def current_commands(owner, row):
    result = {}
    for symbol, key in (("h", "heatingColumn"), ("c", "coolingColumn")):
        value = scalar(row.get(owner.get(key)))
        result[symbol] = value / 100 if value is not None and 0 <= value <= 100 else None
    command = scalar(row.get(owner.get("mixingColumn")))
    minimum = endpoint(owner, row)
    result["d"] = (
        (command - minimum) / (100 - minimum)
        if command is not None
        and 0 <= command <= 100
        and minimum is not None
        and 0 <= minimum < 100
        else None
    )
    return result


def summary(times, active, reasons, raw, confirmed):
    admitted = [60 if end - start == 60 else 0 for start, end in zip(times, times[1:])]
    admitted += [0] if times else []
    active_seconds = sum(dt for dt, running in zip(admitted, active) if running)
    covered = sum(dt for dt, value in zip(admitted, raw) if value is not None)
    fault = sum(dt for dt, value in zip(admitted, confirmed) if value is True)
    evidence = {reason for dt, reason in zip(admitted, reasons) if dt > 0}
    if not times:
        status, reason = "not_assessed", "no_data"
    elif not sum(admitted):
        status, reason = "not_assessed", "no_active_time"
    elif fault:
        status, reason = "fault", None
    elif covered:
        status, reason = "pass", None
    elif active_seconds:
        status = "not_assessed"
        reason = next((reason for reason in REASONS if reason in evidence), "no_coverage")
    else:
        status = "not_assessed"
        reason = next(
            (
                r
                for r in ("unknown_occupancy", "unsupported_operating_mode", "unoccupied")
                if r in evidence
            ),
            "no_active_time",
        )
    return {
        "status": status,
        "reason": reason,
        "activeSeconds": active_seconds,
        "coveredSeconds": covered,
        "faultSeconds": fault,
    }


def evaluate(card, frame, overrides=None, *, apar_binding) -> dict:
    """Evaluate only a trusted APAR card with explicit qualified hardware binding.

    This isolated candidate does not register a capability or change public run().
    """
    number, params, binding = resolve(card, overrides, apar_binding)
    times, rows = input_rows(frame, number, binding)
    result = process(number, times, rows, params, binding)
    result["timeline"] = {
        "timestamps": times,
        "raw": result["raw"].copy(),
        "confirmed": result["confirmed"].copy(),
    }
    return result


def process(number, times, rows, params, binding) -> dict:
    occupied_since = mode_since = known_since = streak_since = previous_mode = None
    banks, changes = {}, deque()
    raw, confirmed, active, reasons = [], [], [], []
    diagnostic = {
        name: []
        for name in [
            "mode",
            "occupied",
            "occupancyElapsedSeconds",
            "modeElapsedSeconds",
            "knownContextElapsedSeconds",
            "trueElapsedSeconds",
            "inputEligibility",
            "normalizedHeatingCommand",
            "normalizedCoolingCommand",
            "normalizedMixingCommand",
            "unrepresentableArithmetic",
            *[DIAGNOSTICS[s] for s in SIGNALS[number] if s != "co"],
        ]
    }
    if number == 28:
        diagnostic["transitionCount"] = []
    for index, (now, row) in enumerate(zip(times, rows)):
        if index and now - times[index - 1] != 60:
            occupied_since = mode_since = known_since = streak_since = previous_mode = None
            banks.clear()
            changes.clear()
        occupied = scalar(row[binding["occupancyColumn"]])
        owner = binding["mode"]
        context = classify_context(
            occupied,
            row.get(owner.get("heatingColumn")),
            row.get(owner.get("coolingColumn")),
            row.get(owner.get("mixingColumn")),
            endpoint(owner, row),
            tolerances=binding["tolerances"],
            supplied=owner["kind"] == "supplied",
            supplied_mode=row.get(owner.get("column")),
        )
        mode = context["mode"]
        normalized = {**current_commands(binding["commands"], row), **context["normalized"]}
        values, row_reason, arithmetic = {}, None, False
        eligible = 1 if number not in (2, 18) else None
        value = confirmation = None
        if occupied != 1:
            occupied_since = mode_since = known_since = streak_since = previous_mode = None
            banks.clear()
            changes.clear()
            row_reason = "unoccupied" if occupied == 0 else "unknown_occupancy"
        else:
            if occupied_since is None:
                occupied_since = now
            if mode is None:
                mode_since = known_since = streak_since = previous_mode = None
                banks.clear()
                changes.clear()
                row_reason = "unknown_context"
            else:
                if known_since is None:
                    known_since = now
                if previous_mode != mode:
                    if previous_mode is not None:
                        changes.append(now)
                    mode_since = now
                    streak_since = None
                    banks.clear()
                previous_mode = mode
                while changes and changes[0] <= now - 3600:
                    changes.popleft()
                for signal in SIGNALS[number]:
                    current = (
                        normalized[signal]
                        if signal in normalized
                        else scalar(row.get(ROLES[signal]))
                    )
                    if signal == "co":
                        values[signal] = current
                        continue
                    if current is None:
                        banks.pop(signal, None)
                        values[signal] = None
                        continue
                    try:
                        old = banks.get(signal)
                        mean = (
                            current
                            if old is None
                            else checked(
                                checked(params["smoothingWeight"] * current)
                                + checked((1 - params["smoothingWeight"]) * old)
                            )
                        )
                        banks[signal] = values[signal] = mean
                    except ArithmeticError:
                        banks.pop(signal, None)
                        values[signal] = None
                        arithmetic = True
                if (
                    number in (2, 18)
                    and values.get("R") is not None
                    and values.get("O") is not None
                ):
                    try:
                        eligible = int(
                            abs(checked(values["R"] - values["O"]))
                            >= params["minimumTemperatureDifference"]
                            and checked(values["O"] - values["R"]) != 0
                        )
                    except ArithmeticError:
                        arithmetic = True
                if mode not in MODES[number]:
                    row_reason = "unsupported_operating_mode"
                elif arithmetic:
                    row_reason = "unrepresentable_arithmetic"
                elif any(v is None for v in values.values()):
                    row_reason = "missing_required_input"
                elif now - occupied_since < params["occupancyDelaySeconds"]:
                    row_reason = "occupancy_delay"
                elif number != 28 and now - mode_since < params["modeDelaySeconds"]:
                    row_reason = "mode_delay"
                elif number == 28 and now - known_since < 3600:
                    row_reason = "transition_window_warmup"
                else:
                    try:
                        value, eligible = predicate(number, values, params, len(changes))
                        if eligible is False:
                            row_reason = "input_ineligible"
                    except ArithmeticError:
                        arithmetic, row_reason = True, "unrepresentable_arithmetic"
        if row_reason is not None:
            value, confirmation, streak_since = None, None, None
        elif value is True:
            if streak_since is None:
                streak_since = now
            confirmation = number == 28 or now - streak_since >= params["ruleDelaySeconds"]
        else:
            confirmation, streak_since = False, None
        raw.append(value)
        confirmed.append(confirmation)
        active.append(occupied == 1 and (mode is None or mode in MODES[number]))
        reasons.append(row_reason)
        snapshot = {
            "mode": mode,
            "occupied": occupied if occupied in (0, 1) else None,
            "occupancyElapsedSeconds": None if occupied_since is None else now - occupied_since,
            "modeElapsedSeconds": None if mode_since is None else now - mode_since,
            "knownContextElapsedSeconds": None if known_since is None else now - known_since,
            "trueElapsedSeconds": (
                None
                if number == 28 or value is None
                else 0
                if streak_since is None
                else now - streak_since
            ),
            "transitionCount": len(changes)
            if known_since is not None and now - known_since >= 3600
            else None,
            "inputEligibility": None if eligible is None else int(eligible),
            "normalizedHeatingCommand": normalized["h"]
            if occupied == 1 and mode is not None
            else None,
            "normalizedCoolingCommand": normalized["c"]
            if occupied == 1 and mode is not None
            else None,
            "normalizedMixingCommand": normalized["d"]
            if occupied == 1 and mode is not None
            else None,
            "unrepresentableArithmetic": int(arithmetic),
        }
        snapshot.update({DIAGNOSTICS[s]: banks.get(s) for s in SIGNALS[number] if s != "co"})
        for name in diagnostic:
            diagnostic[name].append(snapshot[name])
    return {
        "raw": raw,
        "confirmed": confirmed,
        "summary": summary(times, active, reasons, raw, confirmed),
        "diagnostics": diagnostic,
    }
