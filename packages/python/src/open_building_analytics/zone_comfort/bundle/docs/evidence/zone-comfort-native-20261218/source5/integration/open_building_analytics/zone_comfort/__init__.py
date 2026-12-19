"""Proposed maintained explicit canonical zone API, no generic row evaluator."""

from ..cards import describe

IDS = frozenset(("openfdd.zone-co2-hi", "openfdd.zone-rh", "openfdd.zone-temp-sp"))
PROFILE = "oba-zone-comfort-si-pandas-v1"
PATH = "packages/python/src/open_building_analytics/zone_comfort/__init__.py"


def evaluate_zone_comfort(rule_id, frame, **kwargs):
    # Metadata availability precedes caller frame/config access and all native
    # family imports. Source profile is separately exposed/gated, not relabeled.
    if type(rule_id) is not str or rule_id not in IDS:
        return {"error": {"code": "unknown_rule", "path": "/ruleId"}}
    try:
        card = describe(rule_id)
    except KeyError:
        return {"error": {"code": "not_implemented", "path": "/ruleId"}}
    implementations = card.get("implementations")
    python = implementations.get("python") if isinstance(implementations, dict) else None
    if not isinstance(python, dict) or python.get("status") not in {"implemented", "verified"}:
        return {"error": {"code": "not_implemented", "path": "/ruleId"}}
    expected = {"zoneComfort": {"policyId": PROFILE, "ruleId": rule_id}}
    if card.get("pipeline") != expected or python.get("path") != PATH:
        return {"error": {"code": "invalid_configuration", "path": "/card/pipeline"}}
    from canonical_zone3.api import evaluate_frame

    return evaluate_frame(rule_id, frame, **kwargs)
