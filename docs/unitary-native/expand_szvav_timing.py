"""Explicit suppression streaks and no-event-across-gap native envelopes."""

import copy
from expand_szvav_features import load_case, save_case


def reporting_case(label, values, suppression, raw, confirmation, public, summary, segments):
    data = load_case("fc02-fault")
    request = data["request"]
    expected = data["expected"]
    trace = expected["trace"]
    count = len(values)
    times = [f"1970-01-01T00:{minute:02d}:00Z" for minute in range(count)]
    request["timestampsUtc"] = times
    request["columns"] = {key: [v[0]] * count for key, v in request["columns"].items()}
    request["columns"].update(M=values, suppress=suppression)
    request["parameters"]["alarmDelaySeconds"] = 60
    expected["result"].update(
        raw=raw, unsuppressedConfirmed=confirmation, confirmed=public, summary=summary
    )
    trace.update(
        timestampUtc=times,
        state=[{"state": 1, "reason": None}] * count,
        transitionCount=[None] * count,
        heldSeconds=[60] * (count - 1) + [0],
        operatorSuppression=[bool(v) for v in suppression],
        rawReason=["missing_required_input" if v is None else None for v in raw],
    )
    trace["processedMeans"] = {
        "M": [
            {
                "value": v,
                "ready": v is not None,
                "reason": None if v is not None else "current_missing",
            }
            for v in values
        ],
        "R": [{"value": 20, "ready": True, "reason": None}] * count,
        "O": [{"value": 10, "ready": True, "reason": None}] * count,
    }
    template = trace["segments"][0]
    trace["segments"] = []
    for row, reason, covered, fault in segments:
        item = copy.deepcopy(template)
        item.update(
            sourceRow=row,
            raw=raw[row],
            unsuppressedConfirmed=confirmation[row],
            confirmed=public[row],
            operatorSuppression=bool(suppression[row]),
            reason=reason,
            coveredSeconds=covered,
            faultSeconds=fault,
        )
        trace["segments"].append(item)
    return data


def main():
    data = reporting_case(
        "release",
        [0, 0, 0],
        [1, 0, 0],
        [True] * 3,
        [False, True, True],
        [None, True, True],
        {
            "status": "fault",
            "reason": None,
            "activeSeconds": 120,
            "coveredSeconds": 60,
            "faultSeconds": 60,
        },
        [(0, "operator_suppressed", 0, 0), (1, None, 60, 60)],
    )
    save_case(
        "fc02-mature-suppression-release",
        data,
        "Raw true starts streak0 even while suppressed. Alarm60 matures at actualrow60; "
        "suppression releases there, immediately publictrue. First60s active hidden, "
        "next60s covered/fault. Active120,covered60,fault60. Finalrow zero.",
    )
    data = reporting_case(
        "hole",
        [0, None, 0, 0],
        [1, 1, 0, 0],
        [True, None, True, True],
        [False, None, False, True],
        [None, None, False, True],
        {
            "status": "pass",
            "reason": None,
            "activeSeconds": 180,
            "coveredSeconds": 60,
            "faultSeconds": 0,
        },
        [(0, "operator_suppressed", 0, 0), (1, "operator_suppressed", 0, 0), (2, None, 60, 0)],
    )
    save_case(
        "fc02-hidden-hole-resets-streak",
        data,
        "Raw true at0 hidden. MissingM60 gives hidden rawunknown and clears real streak "
        "despite suppression. Release120 starts a new true streak;confirmationfalse "
        "until180. Finaltrue has zero duration;summary pass,active180,covered60,fault0. "
        "Hidden missing bank/raw reason persists at60, public segment suppressed masks it.",
    )
    data = load_case("fc02-moving-bank-test-cut")
    request = data["request"]
    expected = data["expected"]
    trace = expected["trace"]
    request["timestampsUtc"][-1] = "1970-01-01T00:03:00Z"
    trace["timestampUtc"] = request["timestampsUtc"]
    for key in ("raw", "unsuppressedConfirmed", "confirmed"):
        expected["result"][key] = [None, True, None]
    expected["result"]["summary"].update(
        status="not_assessed",
        reason="measurement_warmup",
        activeSeconds=60,
        coveredSeconds=0,
        faultSeconds=0,
    )
    trace["heldSeconds"] = [60, 0, 0]
    trace["rawReason"] = ["measurement_warmup", None, "measurement_warmup"]
    trace["processedMeans"]["M"][-1] = {"value": None, "ready": False, "reason": "gap"}
    trace["segments"] = trace["segments"][:1]
    save_case(
        "fc02-no-cut-across-gap",
        data,
        "Observation60->180 is excluded gap, held0. Teststart90/end150 lie inside gap "
        "and create no segments. Row60 rawtrue is instantaneous only. Row180 M60 bank "
        "incomplete at gap destination reason gap; rawmeasurement_warmup. Only[0,60) "
        "warmup contributes;active60,covered0,fault0. No event retroactively covers gap.",
    )
    data = load_case("fc02-moving-bank-test-cut")
    request = data["request"]
    expected = data["expected"]
    trace = expected["trace"]
    request["columns"]["mode"] = [120, 120, 120]
    for key in ("raw", "unsuppressedConfirmed", "confirmed"):
        expected["result"][key] = [None, None, False]
    expected["result"]["summary"].update(
        status="not_assessed",
        reason="unknown_context",
        activeSeconds=120,
        coveredSeconds=0,
        faultSeconds=0,
    )
    trace["rawReason"] = ["unknown_context", "unknown_context", None]
    for segment in trace["segments"]:
        segment.update(
            raw=None,
            unsuppressedConfirmed=None,
            confirmed=None,
            reason="unknown_context",
            coveredSeconds=0,
            faultSeconds=0,
        )
    save_case(
        "fc02-held-future-mode-remains-missing",
        data,
        "Mode120 is future at original observations0 and60. Atcut90 it remains "
        "originally missing, regardless held clock advance; test bypass cannot repair "
        "missing mode. Rawunknown_context throughout positive120s. Atfinal120 original "
        "mode is valid,bank20 and rawfalse, but zero-duration final row changes no summary.",
    )


if __name__ == "__main__":
    main()
