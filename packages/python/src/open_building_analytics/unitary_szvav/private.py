"""Private source-first SZVAV candidate; educational reference screening only."""

from typing import Any

from .admission import ERRORS, POLICY, RULES, TRANSPORT, Refusal, admit
from .runtime import evaluate


def evaluate_candidate(ruleId: str, rawJSONtext: str) -> dict:
    """Evaluate only an explicitly selected SZ candidate; no public registration."""
    envelope: dict[str, Any] = dict(
        transportId=TRANSPORT, policyId=POLICY, ruleId=ruleId if ruleId in RULES else None
    )
    try:
        if ruleId not in RULES:
            raise Refusal("preflight.unknown", "/ruleId")
        admitted = admit(RULES[ruleId], rawJSONtext)
        result, trace = evaluate(RULES[ruleId], admitted)
        envelope.update(equipmentId=admitted[0]["equipmentId"], result=result, trace=trace)
    except Refusal as error:
        policy = ERRORS[error.kind]
        envelope["error"] = dict(code=policy["code"], path=error.path, message=policy["message"])
    return envelope
