"""Native batch orchestration for the immutable fifteen-rule source profile."""

from typing import Any
import pandas as pd
from ._codec import CodecError
from .binding import PROFILE_ID, binding
from .fc4 import evaluate_hours
from .frame import normalize
from .parameters import resolve
from .predicates import PREDICATES
from .summary import summarize
from .temporal import own_fan, readiness, confirm
from .trace import TraceRow
from .diagnostics import execution_evidence


class SourceProfileError(CodecError):
    """Typed source-profile refusal with stable code/path and no fabricated assessment."""


def evaluate(
    card: dict[str, Any], frame: pd.DataFrame, overrides: dict[str, object] | None = None
) -> dict[str, Any]:
    """Evaluate one explicitly bound UTC equipment history, preserving source batch semantics."""
    try:
        return _evaluate(card, frame, overrides, False)
    except CodecError as failure:
        raise SourceProfileError(failure.code, str(failure), failure.path) from failure


def evaluate_with_diagnostics(
    card: dict[str, Any], frame: pd.DataFrame, overrides: dict[str, object] | None = None
) -> dict[str, Any]:
    """Same one native evaluation, with additive actual execution evidence."""
    try:
        return _evaluate(card, frame, overrides, True)
    except CodecError as failure:
        raise SourceProfileError(failure.code, str(failure), failure.path) from failure


def _evaluate(
    card: dict[str, Any], frame: pd.DataFrame, overrides: dict[str, object] | None, capture: bool
) -> dict[str, Any]:
    profile = binding(card)
    parameters = resolve(profile, overrides)
    history = normalize(profile, frame)
    if capture:
        history.rows[:] = [TraceRow(row) for row in history.rows]
    derived: dict = {}
    summary_capture: dict = {}
    ready: list[bool] | None = None
    source_id = profile["sourceRuleId"]
    enabled = parameters.wire["require_run_proof"] >= 0.5
    fans = [own_fan(row) for row in history.rows]
    proof = [row.get("operating_status") for row in history.rows]
    proven = [not enabled or (value is not None and value > 0.05) for value in proof]
    if source_id == "FC4":
        raw, mode_known, mode_on = evaluate_hours(
            history, fans, parameters, derived if capture else None
        )
        active = proven
        running = [
            fan is True and known and on
            for fan, known, on in zip(fans, mode_known, mode_on, strict=True)
        ]
    else:
        mode_known = [True] * len(history.rows)
        running = [fan is True for fan in fans]
        active = [fan is not None and value for fan, value in zip(fans, proven, strict=True)]
        ready = readiness(fans, source_id, parameters)
        predicate = PREDICATES[source_id]
        raw = []
        for index, row in enumerate(history.rows):
            try:
                raw.append(proven[index] and ready[index] and predicate(row, parameters))
            except CodecError as failure:
                raise CodecError(failure.code, str(failure), f"/rows/{index}") from failure
    holds = [
        duration if known else 0
        for (duration, _gap), known in zip(history.intervals, mode_known, strict=True)
    ]
    confirmed = confirm(raw, holds, history, parameters)
    own_bound = any(
        row.get("supply_fan_operating_status") is not None
        or row.get("supply_fan_command") is not None
        for row in history.rows
    )
    resolved_bound = any(value is not None for value in proof)
    no_proof = (enabled and not resolved_bound) or not own_bound
    common, source = summarize(
        holds, active, confirmed, running, no_proof, summary_capture if capture else None
    )
    result = dict(
        profileId=PROFILE_ID, raw=raw, confirmed=confirmed, summary=common, sourceSummary=source
    )

    if capture:
        diagnostics, execution = execution_evidence(
            profile,
            history,
            parameters,
            overrides,
            fans,
            proven,
            active,
            ready,
            holds,
            derived,
            summary_capture,
        )
        result.update(diagnostics=diagnostics, sourceExecution=execution)
    return result
