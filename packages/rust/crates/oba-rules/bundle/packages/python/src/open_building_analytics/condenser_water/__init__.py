"""Dedicated primary CW sample profile; unavailable until physical qualification."""

from typing import Any

from .errors import PROFILE, RULES, CondenserWaterError
from .gate import ensure_available

__all__ = ["PROFILE", "RULES", "CondenserWaterError", "preflight", "evaluate_exact"]


def preflight(rule_id: object) -> None:
    ensure_available()
    if type(rule_id) is not str or rule_id not in RULES:
        raise CondenserWaterError("rule_identity", "", "Expected an exact primary CW3 selector.")


def evaluate_exact(rule_id: object, raw: object) -> dict[str, Any]:
    preflight(rule_id)
    from .native import evaluate
    from .strict_json import parse

    return evaluate(str(rule_id), parse(raw))
