"""Public actual-DataFrame terminal setback API; no global SDK activation or numerical import."""

from typing import TYPE_CHECKING
from .errors import PROFILE, RULE, SELECTORS, TerminalSetbackUnavailable
from .gate import ensure_available

if TYPE_CHECKING:
    import pandas as pd
    from .result import TerminalSetbackResult


def preflight(rule_id):
    ensure_available()
    if type(rule_id) is not str or rule_id not in SELECTORS:
        raise ValueError("Expected openfdd.vav-2 or VAV-2 terminal-setback selector")


def evaluate_terminal_setback(
    rule_id, frame: "pd.DataFrame", **configuration
) -> "TerminalSetbackResult":
    """Return the real native result, before any publication or comparison projection."""
    preflight(rule_id)
    from .runner import evaluate_frame

    return evaluate_frame(frame, **configuration)


__all__ = [
    "PROFILE",
    "RULE",
    "TerminalSetbackUnavailable",
    "preflight",
    "evaluate_terminal_setback",
]
