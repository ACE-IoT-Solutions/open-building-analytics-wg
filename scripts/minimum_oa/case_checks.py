"""Bind case attribution/result kinds to exact independent source records."""

from scripts.minimum_oa.constants import PROFILE, RULE


def case_identity(case, case_id, kind, basis, expected):
    result_kind = "diagnostic" if "error" in expected else "aggregate"
    if (case.get("id"), case.get("ruleId"), case.get("profileId"), case.get("kind")) != (
        case_id,
        RULE,
        PROFILE,
        kind,
    ):
        raise ValueError("Case identity/profile/kind differs")
    if (
        case.get("resultKind") != result_kind
        or type(case.get("level")) is not int
        or case["level"] != 1
    ):
        raise ValueError("Case result kind/level is not bound to its expected envelope")
    if case.get("basis") != basis:
        raise ValueError("Case authority references/locator/basis kind differ")
