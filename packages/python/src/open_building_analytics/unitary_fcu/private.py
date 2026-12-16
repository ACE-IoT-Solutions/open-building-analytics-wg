"""Private blind candidate ABI; educational reference screening only."""

from .admission import RULES, TRANSPORT, POLICY, Refusal, fail, admit
from .engine import evaluate


def evaluate_request(rule_id, raw):
    selected = rule_id if type(rule_id) is str and rule_id in RULES else None
    try:
        if selected is None:
            fail("preflight.unknown", "/ruleId")
        return evaluate(RULES[selected], admit(RULES[selected], raw))
    except Refusal as e:
        return dict(transportId=TRANSPORT, policyId=POLICY, ruleId=selected, error=e.error)
