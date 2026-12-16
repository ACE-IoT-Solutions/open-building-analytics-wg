"""Hand normalized-mean and independent-window assertions."""

import copy
from expand_szvav_features import load_case, save_case


def main():
    data = load_case("fc10-healthy")
    request = data["request"]
    expected = data["expected"]
    trace = expected["trace"]
    maximum = 1.7976931348623157e308
    request["timestampsUtc"].append("1970-01-01T00:02:00Z")
    for key, values in request["columns"].items():
        request["columns"][key] = [values[0]] * 3
    request["columns"].update(M=[maximum, 0, 0], O=[maximum, 0, 0])
    request["measurementWindowsSeconds"] = {"M": 60, "O": 60}
    for key in ("raw", "unsuppressedConfirmed", "confirmed"):
        expected["result"][key] = [None, False, False]
    expected["result"]["summary"].update(activeSeconds=120, coveredSeconds=60, faultSeconds=0)
    trace.update(
        timestampUtc=request["timestampsUtc"],
        state=[{"state": 3, "reason": None}] * 3,
        transitionCount=[None] * 3,
        heldSeconds=[60, 60, 0],
        operatorSuppression=[False] * 3,
        rawReason=["measurement_warmup", None, None],
    )
    trace["processedMeans"] = {
        key: [
            {"value": None, "ready": False, "reason": "measurement_warmup"},
            {"value": maximum, "ready": True, "reason": None},
            {"value": 0.0, "ready": True, "reason": None},
        ]
        for key in ("M", "O")
    }
    first = copy.deepcopy(trace["segments"][0])
    second = copy.deepcopy(first)
    first.update(
        raw=None,
        unsuppressedConfirmed=None,
        confirmed=None,
        reason="measurement_warmup",
        coveredSeconds=0,
    )
    second.update(sourceRow=1)
    trace["segments"] = [first, second]
    save_case(
        "fc10-normalized-large-bank-scale-zero",
        data,
        "At0 W60 banks incomplete. At60 selected[0,60) contains MAX for60 seconds; "
        "scaleMAX>(MAX/2)/60 selects normalized algorithm. (MAX/MAX)*(60/60)=1*1=1; "
        "clamp1;1*MAX=MAX, finite. Current0 excluded from historical mean but available. "
        "Both meansMAX,MAX subtract exactly+0,abs0>sqrt25 false. At120 window contains "
        "only0:scale0 returns positivezero for both banks. No naive MAX*60 overflow. "
        "First60s warmup,next60s coveredhealthy;active120covered60fault0.",
    )


if __name__ == "__main__":
    main()
