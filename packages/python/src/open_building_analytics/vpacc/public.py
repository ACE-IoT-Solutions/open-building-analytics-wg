"""Card availability and exact public VPACC batch transport."""

from collections.abc import Mapping
import json
from typing import Any

from ..cards import describe
from .admission import CHANNELS, POLICY, NumberToken, VPACCError
from .evaluate import evaluate_candidate, evaluate_wire


def _available(rule_id: object) -> None:
    if not isinstance(rule_id, str) or rule_id not in CHANNELS:
        raise VPACCError("unknown_rule", "/ruleId")
    try:
        card = describe(rule_id)
    except KeyError as error:
        raise VPACCError("unknown_rule", "/ruleId") from error
    capability = card.get("implementations", {}).get("python", {})
    status = capability.get("status") if isinstance(capability, dict) else None
    if not isinstance(status, str) or status not in {"implemented", "verified"}:
        raise NotImplementedError(f"not_implemented: no native Python kernel for {rule_id}")
    expected = {"vpacc": {"policyId": POLICY, "channel": rule_id.removeprefix("vpacc.")}}
    if card.get("pipeline") != expected:
        raise VPACCError("invalid_configuration", "/card/pipeline")


def evaluate_vpacc(
    canonical_id: str,
    frame: object,
    params: object = None,
    *,
    vpacc_binding: object,
) -> dict[str, Any]:
    """Assess one full batch, retaining exact clocks and signed chart diagnostics.

    Availability precedes caller input access. The DataFrame's original index is
    the clock; no timestamp column or prior evaluation state is inferred.
    """
    _available(canonical_id)
    return evaluate_candidate(canonical_id, frame, params, vpacc_binding=vpacc_binding)


def _invalid_constant(value: str) -> None:
    raise ValueError("Non-JSON identifier")


def evaluate_request(request: object) -> dict[str, Any]:
    """Evaluate one exact JSON request or decoded request mapping.

    JSON numbers retain their lexemes until their owned phase. Admission failures
    become the exact native error envelope. Public unavailability remains a
    NotImplementedError outside that envelope. Only ruleId is accessed before
    the availability check; frame, params and binding remain untouched.
    """
    if isinstance(request, (str, bytes, bytearray)):
        try:
            request = json.loads(
                request,
                parse_int=NumberToken,
                parse_float=NumberToken,
                parse_constant=_invalid_constant,
            )
        except (ValueError, TypeError):
            return {"policyId": POLICY, "error": {"code": "invalid_configuration", "path": ""}}
    if not isinstance(request, Mapping):
        return {"policyId": POLICY, "error": {"code": "invalid_configuration", "path": ""}}
    try:
        rule_id = request.get("ruleId")
        _available(rule_id)
        return evaluate_wire(
            rule_id,
            request.get("frame"),
            request.get("params"),
            vpacc_binding=request.get("vpaccBinding"),
        )
    except VPACCError as error:
        return {"policyId": POLICY, "error": {"code": error.code, "path": error.path}}
