"""Literal suppression, proof/context and structural projections from source policy."""

import copy
from expand_szvav_features import load_case, save_case
from expand_szvav_flow import project


def main():
    base = load_case("fc02-fault")
    for value, reason in [(1, "operator_suppressed"), (None, "unknown_reportability")]:
        data = copy.deepcopy(base)
        data["request"]["columns"]["suppress"] = [value, value]
        expected = data["expected"]
        trace = expected["trace"]
        expected["result"]["confirmed"] = [None, None]
        expected["result"]["summary"].update(
            status="not_assessed", reason=reason, coveredSeconds=0, faultSeconds=0
        )
        trace["operatorSuppression"] = [True if value == 1 else None] * 2
        trace["segments"][0].update(
            confirmed=None,
            operatorSuppression=True if value == 1 else None,
            reason=reason,
            coveredSeconds=0,
            faultSeconds=0,
        )
        save_case(
            "fc02-report-" + reason,
            data,
            "Raw true and unsuppressedConfirmed true persist independently of suppression. "
            "Public confirmed null; no coverage/fault; active60. Known suppression gives "
            "operator_suppressed, null reportability gives unknown_reportability. "
            "RawReason remains null because hidden predicate is known.",
        )
    data = copy.deepcopy(base)
    data["request"]["columns"]["proof"] = [None, None]
    project(data, None, "unknown_proof")
    data["expected"]["result"]["summary"]["activeSeconds"] = 0
    data["expected"]["trace"]["segments"][0]["activeSeconds"] = 0
    for bank in data["expected"]["trace"]["processedMeans"]:
        data["expected"]["trace"]["processedMeans"][bank] = [
            {"value": None, "ready": False, "reason": "unknown_proof"}
        ] * 2
    save_case(
        "fc02-unknown-proof",
        data,
        "Null proof is unknown, independently derived state remains1. All banks reset "
        "unknown_proof even withW0. Raw/confirmation unknown; zero active,covered,fault; "
        "unknown_proof wins summary.",
    )
    for label, changes, state_reason in [
        ("command-priority", {"H": None, "C": -1, "D": None, "E": None}, "missing_command"),
        ("invalid-command", {"H": -1}, "invalid_command"),
        ("missing-damper", {"D": None}, "missing_command"),
        ("missing-endpoint", {"E": None}, "missing_endpoint"),
        ("ambiguous-state", {"H": 0, "C": 100, "D": 100, "E": 100}, "ambiguous_state"),
    ]:
        data = copy.deepcopy(base)
        for column, value in changes.items():
            data["request"]["columns"][column] = [value, value]
        project(data, None, "unknown_context")
        obj = {"state": None, "reason": state_reason}
        data["expected"]["trace"]["state"] = [obj, obj]
        data["expected"]["trace"]["segments"][0]["state"] = obj
        save_case(
            "fc02-" + label,
            data,
            "Installed-command failures rank heating before cooling before damper before endpoint. "
            "Minimum100 with cooling100 and damper100 matches states3 and4, hence ambiguous. "
            "Independent banks remain ready. Unknown context remains active60 with "
            "zero coverage/fault;rawReason unknown_context.",
        )
    data = copy.deepcopy(base)
    data["request"]["unitaryBinding"]["MATInstalled"] = False
    data["request"]["columns"] = {}
    project(data, None, "structural_unavailable")
    expected = data["expected"]
    trace = expected["trace"]
    expected["result"]["summary"].update(status="not_applicable", activeSeconds=0)
    trace["state"] = [{"state": None, "reason": "structural_unavailable"}] * 2
    trace["operatorSuppression"] = [None, None]
    trace["segments"] = []
    for bank in trace["processedMeans"]:
        trace["processedMeans"][bank] = [
            {"value": None, "ready": False, "reason": "structural_unavailable"}
        ] * 2
    save_case(
        "fc02-structural-no-fold",
        data,
        "FC02 requires structuralMAT. After static/clock checks absence gives no-fold "
        "projection; no history columns needed. All selected banks/states/raw unknown "
        "structural_unavailable;no segments;zero contributions;not_applicable even "
        "though timestamps admit positive held geometry60,0.",
    )
    # Known unsupported state retains independent temperature-bank readiness.
    data = load_case("fc07-fault")
    data["request"]["columns"].update(H=[0, 0], C=[0, 0], D=[20, 20])
    project(data, None, "operating_state_not_applicable")
    expected = data["expected"]
    trace = expected["trace"]
    expected["result"]["summary"].update(status="not_applicable", activeSeconds=0)
    obj = {"state": 5, "reason": None}
    trace["state"] = [obj, obj]
    trace["segments"][0].update(state=obj, activeSeconds=0)
    save_case(
        "fc07-unsupported-state",
        data,
        "H0,C0,D20,minimum20 is known-other5, not ambiguous. FC07 applies only1. "
        "S18 remains readyW0;raw unknown operating_state_not_applicable. "
        "Unsupported known state contributes zero active;not_applicable,zero durations.",
    )


if __name__ == "__main__":
    main()
