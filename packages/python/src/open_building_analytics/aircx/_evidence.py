"""Complete configured source cohorts and group parent admission."""

from typing import Any

from ._numbers import ArithmeticUnavailable, cell, forward, mean, subtract


def source_unit(cohort: dict, group: str) -> str:
    if cohort["unit"] == "°C":
        return "°F"
    if cohort["unit"] == "Pa":
        return "psi" if group == "hot-water" else "inH2O"
    return cohort["unit"]


def resolve_cohort(cohort: dict, values: dict, group: str) -> tuple:
    raw = [cell(values[m["column"]], cohort["unit"]) for m in cohort["members"]]
    if any(value is None for value in raw):
        return None, [], "missing_evidence"
    try:
        converted = [
            forward(value, source_unit(cohort, group)) for value in raw if value is not None
        ]
        return mean(converted), converted, None
    except ArithmeticUnavailable:
        return None, [], "arithmetic_unavailable"


def proof_state(binding: dict, values: dict, parameters: dict) -> tuple:
    proof = binding["proof"]
    cohort = proof["cohort"]
    if proof["kind"] == "status-any":
        statuses = [cell(values[m["column"]], "1") for m in cohort["members"]]
        if 1.0 in statuses:
            return "on", None, []
        if None in statuses:
            return "unknown", "proof_unknown", [cohort["cohortId"]]
        return "off", None, []
    value, _, reason = resolve_cohort(cohort, values, binding["groupId"])
    if reason:
        return (
            "unknown",
            reason if reason == "arithmetic_unavailable" else "proof_unknown",
            [cohort["cohortId"]],
        )
    return ("on" if value > parameters["operationSpeedThreshold"] else "off"), None, []


def current_parent(binding: dict, values: dict, parameters: dict, spec: dict) -> dict:
    group = binding["groupId"]
    proof, reason, unavailable = proof_state(binding, values, parameters)
    result: dict[str, Any] = {
        "proof": proof,
        "parent": "unknown",
        "reason": reason,
        "unavailable": unavailable,
        "means": {},
        "members": {},
    }
    if proof == "unknown":
        return result
    if proof == "off" and group != "airside":
        result.update(parent="excluded", reason="proof_off")
        return result
    reasons = []
    for role in spec["fullParent"]["requiredCohorts"]:
        cohort = binding["cohorts"][role]
        value, members, issue = resolve_cohort(cohort, values, group)
        if issue:
            reasons.append(issue)
            result["unavailable"].append(cohort["cohortId"])
        else:
            result["means"][role] = value
            result["members"][role] = members
    if reasons:
        result["reason"] = (
            "arithmetic_unavailable" if "arithmetic_unavailable" in reasons else "missing_evidence"
        )
        return result
    result.update(parent="eligible", reason=None)
    if group == "hot-water":
        envelopes = (
            ("loopPressure", "LoopPressure"),
            ("supplyWaterTemperature", "SupplyWaterTemperature"),
            ("returnWaterTemperature", "ReturnWaterTemperature"),
        )
        outside = any(
            not parameters["minimum" + name] < result["means"][role] < parameters["maximum" + name]
            for role, name in envelopes
        )
        if outside:
            result.update(parent="excluded", reason="global_outside_envelope")
    elif group == "economizer":
        envelopes = (
            ("outdoorTemperature", "OutdoorTemperature"),
            ("returnTemperature", "ReturnTemperature"),
            ("mixedTemperature", "MixedTemperature"),
        )
        outside = any(
            not parameters["minimum" + name] < result["means"][role] < parameters["maximum" + name]
            for role, name in envelopes
        )
        if outside:
            result.update(parent="excluded", reason="global_outside_envelope")
            return result
        try:
            separation = abs(
                subtract(
                    result["means"]["outdoorTemperature"], result["means"]["returnTemperature"]
                )
            )
            if separation < parameters["minimumTemperatureSeparation"]:
                result.update(parent="excluded", reason="global_outside_envelope")
        except ArithmeticUnavailable:
            result.update(parent="unknown", reason="arithmetic_unavailable")
    return result
