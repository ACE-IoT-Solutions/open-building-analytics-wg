"""Dedicated exact CHW-1 aggregate facade, unavailable until named physical qualification."""

from typing import Any

from .errors import PROFILE, RULE, ChilledWaterError
from .gate import ensure_available

__all__ = ["PROFILE", "RULE", "ChilledWaterError", "preflight", "evaluate_exact"]


def preflight(rule_id):
    """Validate actual named resources before selector and payload access."""
    ensure_available()
    if type(rule_id) is not str or rule_id != RULE:
        raise ChilledWaterError("rule_identity", "", "Expected exact CHW-1 selector.")


def evaluate_exact(rule_id: object, raw: object) -> dict[str, Any]:
    """Return complete source decimal aggregates; no inferred sample state or controls."""
    preflight(rule_id)
    from .native import evaluate

    return evaluate(raw)
