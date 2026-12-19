"""Native aggregate projection; no invented series, states or measured duration."""

from .model import PROFILE, Scope


def aggregate(rule_id: str, scope: Scope, proxy: float | None):
    return {
        "profileId": PROFILE,
        "ruleId": rule_id,
        "resultKind": "retrospective-aggregate",
        "scope": {"equipmentId": scope.equipment_id, "equipmentKind": scope.equipment_kind},
        "sourceProxy": {"value": proxy, "unit": "source-fixed-720-proxy"},
        "measuredFaultDurationSeconds": None,
        "coveredDurationSeconds": None,
        "faultPercentage": None,
        "severity": None,
    }
