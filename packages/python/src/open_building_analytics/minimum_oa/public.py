"""Dedicated source-aggregate facade; profile availability is separate from global scope."""

from .errors import MinimumOaError, RULE
from .gate import ensure_available


def preflight(rule_id: str = RULE) -> None:
    """Validate fixed named admission before caller selector; never inspect payload."""
    ensure_available()
    if type(rule_id) is not str or rule_id != RULE:
        raise MinimumOaError("rule_identity", "", "Expected exact OA-1 rule selector.")


def evaluate_exact(raw_json: str | bytes, *, rule_id: str = RULE) -> dict:
    """Evaluate complete exact aggregate only after the dedicated physical-profile gate."""
    preflight(rule_id)
    from .native import evaluate

    return evaluate(raw_json)
