"""Explicit event ordering and confirmation-clock hand projections."""

import copy
from expand_szvav_features import load_case, save_case


def base():
    data = load_case("fc02-fault")
    request = data["request"]
    expected = data["expected"]
    trace = expected["trace"]
    request["timestampsUtc"].append("1970-01-01T00:02:00Z")
    request["columns"] = {key: [values[0]] * 3 for key, values in request["columns"].items()}
    trace.update(
        timestampUtc=request["timestampsUtc"],
        state=[{"state": 1, "reason": None}] * 3,
        transitionCount=[None] * 3,
        rawReason=[None] * 3,
        operatorSuppression=[False] * 3,
        heldSeconds=[60, 60, 0],
    )
    for bank in trace["processedMeans"]:
        trace["processedMeans"][bank].append(trace["processedMeans"][bank][0])
    expected["result"]["summary"].update(activeSeconds=120, coveredSeconds=120, faultSeconds=60)
    return data


def segments(data, literals):
    trace = data["expected"]["trace"]
    template = trace["segments"][0]
    trace["segments"] = []
    for row, start, end, event, raw, confirmed, reason in literals:
        item = copy.deepcopy(template)
        item.update(
            sourceRow=row,
            startOffsetSeconds=start,
            endOffsetSeconds=end,
            event=event,
            raw=raw,
            unsuppressedConfirmed=confirmed,
            confirmed=confirmed,
            reason=reason,
            activeSeconds=end - start,
            coveredSeconds=end - start if raw is not None else 0,
            faultSeconds=end - start if confirmed else 0,
        )
        trace["segments"].append(item)


def main():
    data = base()
    request = data["request"]
    result = data["expected"]["result"]
    request["parameters"].update(
        alarmDelaySeconds=120, testModeStartedAt=0, testModeDurationSeconds=60
    )
    result.update(
        raw=[True] * 3, unsuppressedConfirmed=[True, False, True], confirmed=[True, False, True]
    )
    segments(
        data,
        [(0, 0, 60, "observation", True, True, None), (1, 0, 60, "observation", True, False, None)],
    )
    save_case(
        "fc02-test-end-coincident-observation",
        data,
        "Test[0,60) bypasses alarm only inside interval. Rawtrue streak begins0. "
        "At60 coincident observation+testend label observation wins; normaldelay120 "
        "restored while preserving streak,elapsed60<120 =>unconfirmed. "
        "At120 elapsed120 reachesnormaldelay but finalholds0. Faultonly[0,60)60s; "
        "activecovered120. No duplicate segment for coincidentend.",
    )
    data = base()
    request = data["request"]
    result = data["expected"]["result"]
    request["parameters"].update(
        alarmDelaySeconds=120, testModeStartedAt=30, testModeDurationSeconds=60
    )
    result.update(
        raw=[True] * 3, unsuppressedConfirmed=[False, True, True], confirmed=[False, True, True]
    )
    segments(
        data,
        [
            (0, 0, 30, "observation", True, False, None),
            (0, 30, 60, "test_start", True, True, None),
            (1, 0, 30, "observation", True, True, None),
            (1, 30, 60, "test_end", True, False, None),
        ],
    )
    save_case(
        "fc02-test-start-end-cuts",
        data,
        "Rawtrue begins0,normalalarm120 initiallyfalse. Test[30,90) creates only "
        "permittedcuts30,90;effectivealarm0 duringtest gives60faultseconds. "
        "At90 normalelapsed90<120 returnsfalse without clearing continuous rawtrue "
        "streak. Atfinal120 elapsed120trueholds0. Activecovered120,fault60.",
    )
    data = base()
    request = data["request"]
    result = data["expected"]["result"]
    trace = data["expected"]["trace"]
    request["columns"]["mode"] = [0, 0, 0]
    request["parameters"].update(alarmDelaySeconds=45, modeDelaySeconds=30)
    result.update(
        raw=[None, True, True],
        unsuppressedConfirmed=[None, False, True],
        confirmed=[None, False, True],
    )
    result["summary"].update(status="pass", reason=None, coveredSeconds=90, faultSeconds=0)
    trace["rawReason"] = ["mode_delay", None, None]
    segments(
        data,
        [
            (0, 0, 30, "observation", None, None, "mode_delay"),
            (0, 30, 60, "mode_expiry", True, False, None),
            (1, 0, 60, "observation", True, False, None),
        ],
    )
    save_case(
        "fc02-mode-expiry-no-confirmation-cut",
        data,
        "Modechanged0; delay30 creates actual mode_expiry30cut. Before30 rawunknown "
        "mode_delay. Rawtrue starts30. At60 elapsed30<alarm45 false. Deadline75 "
        "does not create a cut;held[60,120) remains unconfirmed though time crosses75. "
        "Atactualfinal120 elapsed90>=45true butholds0. Active120,covered90,fault0 pass.",
    )


if __name__ == "__main__":
    main()
