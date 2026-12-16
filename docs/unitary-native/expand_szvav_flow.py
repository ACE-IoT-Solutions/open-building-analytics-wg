"""Explicit FC06 branch-local hand witnesses, expanded without predicate evaluation."""

import copy
from expand_szvav_features import load_case, save_case


def project(data, truth, reason):
    expected = data["expected"]
    trace = expected["trace"]
    for kind in ("raw", "unsuppressedConfirmed", "confirmed"):
        expected["result"][kind] = [truth, truth]
        trace["segments"][0][kind] = truth
    expected["result"]["summary"].update(
        status="not_assessed" if truth is None else "fault" if truth else "pass",
        reason=reason,
        activeSeconds=60,
        coveredSeconds=0 if truth is None else 60,
        faultSeconds=60 if truth is True else 0,
    )
    trace["rawReason"] = [reason, reason]
    trace["segments"][0].update(
        reason=reason,
        coveredSeconds=0 if truth is None else 60,
        faultSeconds=60 if truth is True else 0,
    )


def main():
    base = load_case("fc06-healthy")
    station = copy.deepcopy(base)
    station["request"]["unitaryBinding"].update(
        method="airflowStation",
        outdoorFlowStation={"column": "OA", "unit": "m³/s", "scope": "own outdoor station"},
    )
    # R20,O12,M18:guard8 true; distance2>6 false. total4,demand1 ->minimum25.
    for name, oa, truth in [("station-false", 1, False), ("station-true", 4, True)]:
        data = copy.deepcopy(station)
        data["request"]["columns"]["OA"] = [oa, oa]
        project(data, truth, None)
        save_case(
            "fc06-" + name,
            data,
            f"Guard8>=6 true; distance2>6 false; station100*({oa}/4)="
            f"{25 if oa == 1 else 100};minimum100*(1/4)=25;difference"
            f"{0 if oa == 1 else 75}>30 is {truth}. All primitives exact.",
        )
        absent = copy.deepcopy(data)
        absent["request"]["unitaryBinding"]["MATInstalled"] = False
        del absent["request"]["columns"]["M"]
        absent["expected"]["trace"]["processedMeans"]["M"] = [
            {"value": None, "ready": False, "reason": "structural_unavailable"}
        ] * 2
        project(absent, True if truth else None, None if truth else "structural_branch_unavailable")
        save_case(
            "fc06-" + name + "-no-MAT",
            absent,
            "No MAT is physical structural absence. Shared R/O guard remains8>=6. "
            f"Selected station branch {truth}; true OR unavailable=true, "
            "false OR unavailable=unknown/structural_branch_unavailable. No fabricated MAT.",
        )
    linear = copy.deepcopy(station)
    linear["request"]["unitaryBinding"]["totalFlow"] = {
        "source": "derived",
        "fanSpeedColumn": "speed",
        "designCoolingFlow": {"constant": 4, "unit": "m³/s"},
        "MaxCoolSpeed": {"constant": 100, "unit": "%"},
        "scope": "own supply",
    }
    del linear["request"]["columns"]["total"]
    linear["request"]["columns"].update(speed=[50, 50], OA=[0.5, 0.5], demand=[0, 0])
    project(linear, False, None)
    save_case(
        "fc06-linear-total",
        linear,
        "Ordered total=(50*4)/100=2 exact. Station100*(0.5/2)=25; "
        "minimum100*(0/2)=0;25>30 false. Distance2>6 false. "
        "Squaring speed ratio would produce wrong total1 and wrong branch50>30.",
    )
    for m, truth, reason in [(18, None, "arithmetic_unavailable"), (12, True, None)]:
        overflow = copy.deepcopy(linear)
        overflow["request"]["unitaryBinding"]["totalFlow"]["designCoolingFlow"]["constant"] = (
            1.7976931348623157e308
        )
        overflow["request"]["columns"].update(speed=[100, 100], M=[m, m])
        overflow["expected"]["trace"]["processedMeans"]["M"] = [
            {"value": m, "ready": True, "reason": None}
        ] * 2
        project(overflow, truth, reason)
        save_case(
            f"fc06-derived-overflow-M{m}",
            overflow,
            "Guard8>=6 true. Ordered speed100*MAX overflows before division; "
            "dependent total/fraction unknown/arithmetic_unavailable. "
            + (
                "Distance2>6 false =>false OR unknown unknown."
                if m == 18
                else "Distance8>0 true =>true OR unknown true; rawReason null."
            ),
        )
    for total, label in [(0, "zero"), (-1, "negative")]:
        data = copy.deepcopy(base)
        data["request"]["columns"]["total"] = [total, total]
        project(data, None, "input_ineligible")
        save_case(
            "fc06-total-" + label,
            data,
            f"Guard8>=6 true;distance2>6 false. Selected total{total} violates positive domain; "
            "fraction unknown/input_ineligible; false OR unknown unknown.",
        )
    data = copy.deepcopy(base)
    data["request"]["columns"]["demand"] = [-1, -1]
    project(data, None, "input_ineligible")
    save_case(
        "fc06-negative-demand",
        data,
        "Guard8>=6 true;distance2>6 false; active demand-1 violates nonnegative domain; "
        "dependent fraction unknown/input_ineligible.",
    )


if __name__ == "__main__":
    main()
