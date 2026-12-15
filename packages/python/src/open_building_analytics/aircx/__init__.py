"""Exact AIRCx observed-window and calendar results, with explicit commissioned binding.

The ten-field result is separate from the canonical raw/confirmed series API.
UTC microseconds and binary64 wire witnesses retain their original exact strings.
"""

from typing import Any

from ..cards import describe
from ._binding import GROUPS, PROFILE
from ._engine import evaluate_condition as _evaluate

__all__ = ["evaluate_condition"]


def evaluate_condition(
    condition_id: str,
    frame: object,
    *,
    aircx_binding: object,
    parameters: object = None,
) -> dict[str, Any]:
    """Return the exact ten-field result or a typed code/path refusal envelope.

    Availability precedes all caller data. The frame is the explicit columns/rows
    JSON table, preserving original UTC text or decimal integer microseconds;
    it is not converted through a pandas or floating-point plotting clock.
    """
    if not isinstance(condition_id, str) or condition_id not in GROUPS:
        return {"error": {"code": "unknown_rule", "path": "/conditionId"}}
    try:
        card = describe(condition_id)
    except KeyError:
        return {"error": {"code": "not_implemented", "path": "/conditionId"}}
    capability = card.get("implementations", {}).get("python", {})
    if capability.get("status") not in {"implemented", "verified"}:
        return {"error": {"code": "not_implemented", "path": "/conditionId"}}
    expected = {
        "aircx": {
            "policyId": PROFILE,
            "conditionId": condition_id,
            "groupId": GROUPS[condition_id],
        }
    }
    if card.get("pipeline") != expected:
        return {"error": {"code": "invalid_configuration", "path": "/card/pipeline"}}
    return _evaluate(condition_id, frame, aircx_binding=aircx_binding, parameters=parameters)
