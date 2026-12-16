"""Availability boundary for the fixed RESET/TRIM screening request API.

These are educational reference screening rules, not commissioned controls.
Canonical card admission is deliberately separate from this native port.
"""

from collections.abc import Mapping
from typing import Any, cast

from ..cards import describe
from .admission import CONTROLS, PROFILE
from .evaluator import evaluate_request as _evaluate_request

CARD_IDS = {"RESET-1": "openfdd.reset-1", "TRIM-1": "openfdd.trim-1"}


class ResetTrimError(ValueError):
    """Stable admission, availability or source execution failure."""

    def __init__(self, code: str, path: str, sqlstate: str | None = None):
        self.code = code
        self.path = path
        self.sqlstate = sqlstate
        super().__init__(f"{code}: {path}")

    def envelope(self) -> dict[str, Any]:
        error = {"code": self.code, "path": self.path}
        if self.sqlstate is not None:
            error["sqlstate"] = self.sqlstate
        return {"error": error}


def _available(request: object) -> None:
    # Identity selection is the only request work before metadata availability.
    keys = {"profile_id", "rule_id", "poll_seconds", "parameters", "history"}
    if not isinstance(request, Mapping) or set(request) != keys:
        raise ResetTrimError("shape", "")
    if request["profile_id"] != PROFILE:
        raise ResetTrimError("profile", "/profile_id")
    rule = request["rule_id"]
    if not isinstance(rule, str) or rule not in CONTROLS:
        raise ResetTrimError("rule", "/rule_id")
    try:
        card = describe(CARD_IDS[rule])
    except KeyError:
        raise ResetTrimError("not_implemented", "/rule_id") from None
    implementations = card.get("implementations")
    capability = implementations.get("python") if isinstance(implementations, dict) else None
    status = capability.get("status") if isinstance(capability, dict) else None
    if not isinstance(status, str) or status not in {"implemented", "verified"}:
        raise ResetTrimError("not_implemented", "/rule_id")
    if card.get("id") != CARD_IDS[rule] or card.get("family") != "openfdd":
        raise ResetTrimError("invalid_configuration", "/card")


def evaluate_reset_trim(request: object) -> dict[str, Any]:
    """Evaluate one exact profile request, raising a typed error on failure.

    Availability precedes poll, parameters, history and scientific evaluation.
    The caller owns the history; no data frame conversion, resampling, control
    action, trailing hold or alternate profile is inferred.
    """
    _available(request)
    response = _evaluate_request(cast(Mapping[str, Any], request))
    if "error" in response:
        error = response["error"]
        raise ResetTrimError(error["code"], error["path"], error.get("sqlstate"))
    return response


def evaluate_request(request: object) -> dict[str, Any]:
    """Return the exact success response or a complete typed error envelope."""
    try:
        return evaluate_reset_trim(request)
    except ResetTrimError as error:
        return error.envelope()
