"""Literal moving-bank/control-cut witness from explicit hand arithmetic."""

from typing import Any

from expand_szvav_features import load_case, save_case


def main():
    data = load_case("fc02-fault")
    request = data["request"]
    request["timestampsUtc"] = [
        "1970-01-01T00:00:00Z",
        "1970-01-01T00:01:00Z",
        "1970-01-01T00:02:00Z",
    ]
    for column, values in request["columns"].items():
        request["columns"][column] = [values[0]] * 3
    request["columns"]["M"] = [0, 20, 20]
    request["measurementWindowsSeconds"]["M"] = 60
    request["parameters"].update(testModeStartedAt=90, testModeDurationSeconds=60)
    expected = data["expected"]
    for key in ("raw", "unsuppressedConfirmed", "confirmed"):
        expected["result"][key] = [None, True, False]
    expected["result"]["summary"].update(activeSeconds=120, coveredSeconds=60, faultSeconds=30)
    trace = expected["trace"]
    trace["timestampUtc"] = request["timestampsUtc"]
    trace["state"] = [{"state": 1, "reason": None}] * 3
    trace["transitionCount"] = [None] * 3
    trace["rawReason"] = ["measurement_warmup", None, None]
    trace["operatorSuppression"] = [False] * 3
    trace["heldSeconds"] = [60, 60, 0]
    trace["processedMeans"] = {
        "M": [
            {"value": None, "ready": False, "reason": "measurement_warmup"},
            {"value": 0, "ready": True, "reason": None},
            {"value": 20, "ready": True, "reason": None},
        ],
        "R": [{"value": 20, "ready": True, "reason": None}] * 3,
        "O": [{"value": 10, "ready": True, "reason": None}] * 3,
    }
    template = trace["segments"][0]
    segments = []
    for row, start, end, event, raw, reason, covered, fault in [
        (0, 0, 60, "observation", None, "measurement_warmup", 0, 0),
        (1, 0, 30, "observation", True, None, 30, 30),
        (1, 30, 60, "test_start", False, None, 30, 0),
    ]:
        segment: dict[str, Any] = dict(template)
        segment.update(
            sourceRow=row,
            startOffsetSeconds=start,
            endOffsetSeconds=end,
            event=event,
            raw=raw,
            unsuppressedConfirmed=raw,
            confirmed=raw,
            reason=reason,
            activeSeconds=end - start,
            coveredSeconds=covered,
            faultSeconds=fault,
        )
        segments.append(segment)
    trace["segments"] = segments
    save_case(
        "fc02-moving-bank-test-cut",
        data,
        "At0 W_M60 has no history: unknown/warmup. At60 trailing[0,60) has "
        "M0*60/60=0; currentM20 is available but excluded from mean;0+3<min(19,9) true. "
        "Test starts90 within held row60, creating permitted control cut. Trailing[30,90) "
        "has0 for30 seconds and20 for30: chronological0*30+20*30=600;600/60=10. "
        "10+3<9 false. At120 mean20;23<9 false. R/O W0 remain20/10. "
        "Only[60,90) faults30s;[90,120) covered healthy30s; warmup60s; "
        "active120,covered60,fault30. Test end150 occurs beyond final zero-duration row. "
        "No window-completion cut is invented. All arithmetic exact binary64.",
    )


if __name__ == "__main__":
    main()
