"""Native canonical evaluator; catalog metadata may describe unavailable source profiles."""

from collections import defaultdict
from collections.abc import Callable

import pandas as pd

from .cards import describe
from .core.confirm import Confirmation
from .core.gates import finite, run_proof
from .core.operands import KernelResult
from .core.holdoff import commissioning_active, mode_change_suppressed
from .core.result import RuleResult
from .core.smoothing import rolling_mean, rolling_values
from .core.status import assessment_status
from .core.timebase import held_seconds, timer_events, timestamps
from .rules.g36.mzvav.fc01 import predicate as fc01
from .rules.g36.mzvav.fc02 import predicate as fc02
from .rules.g36.mzvav.fc03 import predicate as fc03
from .independent_engine import evaluate as evaluate_independent
from .rules.g36.mzvav.fc04 import predicate as fc04
from .rules.g36.mzvav.fc05 import predicate as fc05
from .rules.g36.mzvav.fc06 import predicate as fc06
from .rules.g36.mzvav.fc07 import predicate as fc07
from .rules.g36.mzvav.fc08 import predicate as fc08
from .rules.g36.mzvav.fc09 import predicate as fc09
from .rules.g36.mzvav.fc10 import predicate as fc10
from .rules.g36.mzvav.fc11 import predicate as fc11
from .rules.g36.mzvav.fc12 import predicate as fc12
from .rules.g36.mzvav.fc13 import predicate as fc13
from .rules.g36.mzvav.fc14 import predicate as fc14
from .rules.g36.mzvav.fc15 import predicate as fc15
from .rules.oba.sensor.flatline import predicate as flatline

PREDICATES: dict[str, Callable[..., bool | None | KernelResult]] = {
    "g36.mzvav.fc01": fc01,
    "g36.mzvav.fc02": fc02,
    "g36.mzvav.fc03": fc03,
    "g36.mzvav.fc04": fc04,
    "g36.mzvav.fc05": fc05,
    "g36.mzvav.fc06": fc06,
    "g36.mzvav.fc07": fc07,
    "g36.mzvav.fc08": fc08,
    "g36.mzvav.fc09": fc09,
    "g36.mzvav.fc10": fc10,
    "g36.mzvav.fc11": fc11,
    "g36.mzvav.fc12": fc12,
    "g36.mzvav.fc13": fc13,
    "g36.mzvav.fc14": fc14,
    "g36.mzvav.fc15": fc15,
    "oba.sensor.flatline": flatline,
}


def run(
    rule_id: str,
    frame: pd.DataFrame,
    params: dict | None = None,
    *,
    apar_binding: dict | None = None,
    screening_binding: dict | None = None,
) -> RuleResult:
    """Evaluate SI, UTC role-named data; defaults are read from the rule card."""
    card = describe(rule_id)
    capability = card.get("implementations", {}).get("python", {})
    status = capability.get("status") if isinstance(capability, dict) else None
    if not isinstance(status, str) or status not in {"implemented", "verified"}:
        raise NotImplementedError(f"not_implemented: no native Python kernel for {rule_id}")
    if rule_id.startswith("g36.fcu.") or "unitary" in card["pipeline"]:
        api = (
            "evaluate_unitary_szvav" if rule_id.startswith("g36.szvav.") else "evaluate_unitary_fcu"
        )
        raise ValueError(f"batch_only: use {api} with raw JSON")
    if (
        rule_id
        in {
            "openfdd.sched-1",
            "openfdd.sched-247",
            "openfdd.sched-motor-offhrs",
            "openfdd.short-cycle",
        }
        or "scheduleRuntime" in card["pipeline"]
    ):
        raise ValueError("batch_only: use evaluate_schedule_runtime with an exact profile request")
    if "vpacc" in card["pipeline"]:
        raise ValueError(
            "batch_only: use evaluate_vpacc with explicit vpacc_binding and exact "
            "full-batch diagnostics"
        )
    if rule_id in {"openfdd.reset-1", "openfdd.trim-1"}:
        raise ValueError("batch_only: use evaluate_reset_trim with an exact fixed-profile request")
    if "aircx" in card["pipeline"]:
        raise ValueError(
            "batch_only: use evaluate_aircx with explicit aircx_binding and exact "
            "completed-window output; canonical raw/confirmed projection is unavailable"
        )
    if "economizerScreening" in card["pipeline"]:
        raise ValueError(
            "batch_only: use evaluate_economizer with explicit economizer_binding "
            "and qualified passive weather; immediate streaming completion is unavailable"
        )
    if "sourceScreening" in card["pipeline"]:
        from .source_screening.contracts import ScreeningError
        from .source_screening.public import evaluate_batch

        if apar_binding is not None:
            from .source_screening.contracts import definition, parameters

            parameters(definition(rule_id), params)
            raise ScreeningError(
                "invalid_binding",
                "apar_binding is not valid for a screening profile",
                "/apar_binding",
            )
        return evaluate_batch(rule_id, frame, params, screening_binding=screening_binding)
    if screening_binding is not None:
        from .source_screening.contracts import ScreeningError

        raise ScreeningError(
            "invalid_binding",
            "screening_binding is only valid for sourceScreening",
            "/screening_binding",
        )
    if "apar" in card["pipeline"]:
        from .apar import APARError, evaluate

        if apar_binding is None:
            raise APARError(
                "invalid_configuration", "/apar_binding", "explicit APAR binding required"
            )
        return RuleResult(**evaluate(card, frame, params, apar_binding=apar_binding))
    if apar_binding is not None:
        from .apar import APARError

        raise APARError("invalid_configuration", "/apar_binding", "binding is only valid for APAR")
    if "profile" in card["pipeline"]:
        from .source_profile import evaluate_batch

        return evaluate_batch(card, frame, params)
    if rule_id not in PREDICATES:
        raise NotImplementedError(f"not_implemented: no native Python kernel for {rule_id}")
    definitions = {item["name"]: item for item in card["parameters"]}
    parameters = {name: item["default"] for name, item in definitions.items()}
    for name, value in (params or {}).items():
        if name not in definitions:
            raise ValueError(f"unknown parameter: {name}")
        definition = definitions[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"parameter must be numeric: {name}")
        number = finite(value)
        if number is None or not definition["min"] <= number <= definition["max"]:
            raise ValueError(f"parameter outside allowed range: {name}")
        parameters[name] = number
    required = [item["name"] for item in card["roles"]["required"]]
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"missing required role columns: {sorted(missing)}")
    if "windows" in card["pipeline"]["smoothing"]:
        return evaluate_independent(frame, card, parameters, PREDICATES[rule_id])
    frame, original_positions = timer_events(frame, card, parameters)
    times = timestamps(frame)
    gap = parameters["maxGapSeconds"]
    durations = held_seconds(times, gap)
    history = defaultdict(list)
    confirmation = Confirmation()
    raw_series, confirmed_series = [], []
    diagnostic_names = {
        "g36.mzvav.fc01": ["averagedPressure", "rawInstant"],
        "g36.mzvav.fc04": ["transitionCount"],
        "oba.sensor.flatline": ["rollingRange"],
    }[rule_id]
    if card["pipeline"].get("testMode"):
        diagnostic_names += ["modeSuppressed", "testModeActive"]
    diagnostics = {name: [] for name in diagnostic_names}
    active_seconds = 0.0
    proofs = []
    started: float | None = None
    for index, now in enumerate(times):
        values = {role: finite(frame.iloc[index][role]) for role in required}
        for definition in card["roles"]["required"]:
            allowed = definition.get("allowedValues")
            if allowed is not None and values[definition["name"]] not in allowed:
                values[definition["name"]] = None
        mode_stage = card["pipeline"].get("modeChangeSuppression")
        if mode_stage:
            mode_role = mode_stage["lastChangedRole"]
            changed_at = values[mode_role]
            if changed_at is not None and changed_at > now:
                values[mode_role] = None
        test_stage = card["pipeline"].get("testMode")
        testing = bool(test_stage) and commissioning_active(
            now,
            parameters[test_stage["startedAtParameter"]],
            parameters[test_stage["durationParameter"]],
        )
        gate = run_proof(values.get("supply_fan_operating_status"))
        proofs.append(gate)
        if gate:
            active_seconds += durations[index]
        broken = index > 0 and now - times[index - 1] > gap
        valid = gate is True and all(value is not None for value in values.values())
        if broken or gate is not True:
            started = None
        if gate is True and started is None:
            started = now
        if broken or not valid:
            history.clear()
            confirmation.since = None
        raw = None
        operands: dict[str, float | None] = {name: None for name in diagnostic_names}
        if test_stage:
            operands["testModeActive"] = float(testing)
            if mode_stage:
                changed = values[mode_stage["lastChangedRole"]]
                if changed is not None:
                    operands["modeSuppressed"] = float(
                        mode_change_suppressed(
                            now,
                            changed,
                            parameters[mode_stage["secondsParameter"]],
                        )
                    )
        if valid:
            assert started is not None
            for role, value in values.items():
                history[role].append((now, value))
            evaluated = _predicate(rule_id, values, history, now, parameters, operands)
            mode_suppressed = False
            if mode_stage:
                mode_changed_at = values[mode_stage["lastChangedRole"]]
                assert mode_changed_at is not None
                mode_suppressed = mode_change_suppressed(
                    now,
                    mode_changed_at,
                    parameters[mode_stage["secondsParameter"]],
                )
            if now - started >= parameters["holdoffSeconds"] and (testing or not mode_suppressed):
                raw = evaluated
        for name in diagnostic_names:
            diagnostics[name].append(operands[name])
        delay = 0 if testing else parameters["confirmationSeconds"]
        confirmed = confirmation.step(now, raw, delay)
        raw_series.append(raw)
        confirmed_series.append(confirmed)
    covered = sum(d for d, value in zip(durations, confirmed_series) if value is not None)
    fault = sum(d for d, value in zip(durations, confirmed_series) if value is True)
    status, reason, fault = assessment_status(
        bool(times),
        proofs,
        active_seconds,
        covered,
        fault,
        parameters["coverageFloor"],
    )
    return RuleResult(
        [raw_series[index] for index in original_positions],
        [confirmed_series[index] for index in original_positions],
        {
            "status": status,
            "reason": reason,
            "faultSeconds": fault,
            "coveredSeconds": covered,
            "activeSeconds": active_seconds,
        },
        {
            name: [values[index] for index in original_positions]
            for name, values in diagnostics.items()
        },
        {"timestamps": times, "raw": raw_series, "confirmed": confirmed_series},
    )


def _predicate(rule_id, values, history, now, parameters, diagnostics):
    if rule_id == "g36.mzvav.fc01":
        diagnostics["rawInstant"] = float(fc01(values, parameters))
        pressure = rolling_mean(
            history["discharge_air_static_pressure"], now, parameters["smoothingSeconds"]
        )
        diagnostics["averagedPressure"] = pressure
        if pressure is None:
            return None
        values["discharge_air_static_pressure"] = pressure
    elif rule_id == "g36.mzvav.fc04":
        states = rolling_values(history["operating_state"], now, parameters["windowSeconds"])
        if states is None:
            return None
        values["transition_count"] = sum(a != b for a, b in zip(states, states[1:]))
        diagnostics["transitionCount"] = float(values["transition_count"])
    else:
        samples = rolling_values(history["sensor_value"], now, parameters["windowSeconds"])
        if samples is None:
            return None
        samples = samples[:-1]
        values["rolling_range"] = max(samples) - min(samples)
        diagnostics["rollingRange"] = values["rolling_range"]
    return bool(PREDICATES[rule_id](values, parameters))
