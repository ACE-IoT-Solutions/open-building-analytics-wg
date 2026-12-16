"""Catalog boundary for educational source screening, not commissioned controls."""

from ..cards import describe
from .ingress import PROFILE, SLUGS, decode

IMPLEMENTATION = "packages/python/src/open_building_analytics/schedule_runtime/public.py"
CARD_IDS = {"openfdd." + slug: source for source, slug in SLUGS.items()}


class ScheduleRuntimeError(ValueError):
    """Stable public availability or source-profile refusal."""

    def __init__(self, response):
        self.response = response
        self.kind = response["error"]["kind"]
        self.path = response["error"]["path"]
        super().__init__(response["error"]["message"])

    def envelope(self):
        return self.response


def _refuse(source, kind, path, message):
    raise ScheduleRuntimeError(
        {
            "profile": PROFILE,
            "ruleId": source,
            "error": {"kind": kind, "path": path, "message": message},
        }
    )


def evaluate_schedule_runtime(rule_id: str, request_json: str):
    """Check selected-card availability before accessing raw request syntax."""
    source = CARD_IDS.get(rule_id) if isinstance(rule_id, str) else None
    if source is None:
        _refuse(None, "unknown_rule", "/ruleId", "Unknown schedule/runtime rule.")
    try:
        card = describe(rule_id)
    except KeyError:
        card = {}
    capability = card.get("implementations", {}).get("python", {})
    if capability.get("status") not in {"implemented", "verified"}:
        _refuse(
            source, "not_implemented", "/ruleId", "Native Python implementation is unavailable."
        )
    binding = {"profileId": PROFILE, "sourceId": source}
    if (
        card.get("id") != rule_id
        or card.get("family") != "openfdd"
        or card.get("pipeline", {}).get("scheduleRuntime") != binding
        or capability.get("path") != IMPLEMENTATION
    ):
        _refuse(source, "invalid_configuration", "/card", "Native card binding is inconsistent.")
    if not isinstance(request_json, str):
        from .ingress import POLICY

        policy = POLICY["json.syntax"]
        _refuse(source, policy["kind"], "", policy["message"])
    # Identity mismatch is transport admission, never an alternate selected rule.
    try:
        request = decode(request_json)
    except Exception:
        request = None
    if (
        isinstance(request, dict)
        and request.get("profile") == PROFILE
        and isinstance(request.get("ruleId"), str)
        and request["ruleId"] in SLUGS
    ):
        if request["ruleId"] != source:
            _refuse(
                source, "invalid_configuration", "/ruleId", "Selected rule and request disagree."
            )
    from .evaluator import run

    response = run(request_json)
    if "error" in response:
        raise ScheduleRuntimeError(response)
    return response


def evaluate_request(rule_id: str, request_json: str):
    """Return a success or complete refusal envelope without external engines."""
    try:
        return evaluate_schedule_runtime(rule_id, request_json)
    except ScheduleRuntimeError as error:
        return error.envelope()
