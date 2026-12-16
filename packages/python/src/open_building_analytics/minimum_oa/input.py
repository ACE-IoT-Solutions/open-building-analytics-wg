"""Public-only source equipment text constraint; reviewed clock/column primitives reused."""

from .._oa1_candidate.admission import Oa1Error, PROFILE, RULE
from .._oa1_candidate.input import binding as private_binding
from .._oa1_candidate.input import closed, clocks, columns


def prepare(request):
    closed(
        request,
        ("profileId", "ruleId", "binding", "parameterization", "timestampUtc", "columns"),
        (),
        "request_shape",
        "",
    )
    if request["profileId"] != PROFILE or request["ruleId"] != RULE:
        raise Oa1Error("rule_identity", "", "Expected exact OA-1 profile/rule identity")
    bound = closed(
        request["binding"],
        ("equipmentId", "roles", "physicalQualification"),
        (),
        "binding",
        "/binding",
    )
    equipment = bound["equipmentId"]
    if not isinstance(equipment, str) or not equipment or "\x00" in equipment:
        raise Oa1Error(
            "binding",
            "/binding/equipmentId",
            "Equipment identity must be nonempty text without NUL.",
        )
    bound = private_binding(request)
    ticks = clocks(request["timestampUtc"])
    return bound, ticks, columns(request, bound, len(ticks))
