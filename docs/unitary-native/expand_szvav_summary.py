"""Literal coverage-floor, empty and public-reason precedence assertions."""

from expand_szvav_features import load_case, save_case


def main():
    for floor, status, reason in [
        (0.5, "pass", None),
        (0.75, "not_assessed", "insufficient_coverage"),
    ]:
        data = load_case("fc10-normalized-large-bank-scale-zero")
        data["request"]["parameters"]["coverageFloor"] = floor
        data["expected"]["result"]["summary"].update(status=status, reason=reason)
        save_case(
            "fc10-coverage-floor-" + str(floor),
            data,
            f"Active120,covered60,fault0. Binary64 exact ratio60/120=0.5. "
            f"0.5>={floor} is {floor == 0.5}; status{status},reason{reason}. "
            "Readiness reasons do not outrank positive coverage/floor decision.",
        )
    for label, base, structural in [
        ("empty", "fc02-healthy", False),
        ("structural-empty", "fc02-structural-no-fold", True),
    ]:
        data = load_case(base)
        request = data["request"]
        expected = data["expected"]
        trace = expected["trace"]
        request["timestampsUtc"] = []
        request["columns"] = {key: [] for key in request["columns"]}
        for key in ("raw", "unsuppressedConfirmed", "confirmed"):
            expected["result"][key] = []
        expected["result"]["summary"].update(
            status="not_applicable" if structural else "not_assessed",
            reason="structural_unavailable" if structural else "no_data",
            activeSeconds=0,
            coveredSeconds=0,
            faultSeconds=0,
        )
        for key in (
            "timestampUtc",
            "state",
            "transitionCount",
            "rawReason",
            "operatorSuppression",
            "heldSeconds",
            "segments",
        ):
            trace[key] = []
        trace["processedMeans"] = {key: [] for key in trace["processedMeans"]}
        save_case(
            "fc02-" + label,
            data,
            "Empty valid batch has all original arrays empty and zero durations. "
            "Static structural omission precedes empty no_data; no invented row or segment.",
        )
    data = load_case("fc08-finite-overflow")
    data["request"]["columns"]["suppress"] = [None, None]
    expected = data["expected"]
    trace = expected["trace"]
    expected["result"]["summary"]["reason"] = "unknown_reportability"
    trace["operatorSuppression"] = [None, None]
    trace["segments"][0].update(operatorSuppression=None, reason="unknown_reportability")
    save_case(
        "fc08-reportability-before-arithmetic",
        data,
        "Hidden rawReason arithmetic_unavailable from finite-input overflow. Null suppression "
        "makes public segment unknown_reportability, which outranks arithmetic summary "
        "reason;active60,covered0,fault0. Bank diagnostics unaffected.",
    )
    data = load_case("fc08-finite-overflow")
    data["request"]["columns"]["suppress"] = [1, 1]
    expected = data["expected"]
    trace = expected["trace"]
    expected["result"]["summary"]["reason"] = "operator_suppressed"
    trace["operatorSuppression"] = [True, True]
    trace["segments"][0].update(operatorSuppression=True, reason="operator_suppressed")
    save_case(
        "fc08-suppression-masks-hidden-arithmetic",
        data,
        "RawReason arithmetic_unavailable remains visible while known suppression "
        "makes public segment operator_suppressed. All active context deliberately "
        "suppressed, no competing unknownproof/context/reportability: summary "
        "operator_suppressed,active60covered0fault0,not arithmetic_unavailable.",
    )


if __name__ == "__main__":
    main()
