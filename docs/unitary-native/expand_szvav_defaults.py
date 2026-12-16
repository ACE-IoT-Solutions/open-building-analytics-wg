"""Default-window healthy controls with explicit hand timing, no detector evaluator."""

import copy
from expand_szvav_features import load_case, save_case


def main():
    for rule in (2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15):
        data = load_case(f"fc{rule:02d}-healthy")
        request = data["request"]
        expected = data["expected"]
        trace = expected["trace"]
        times = [f"1970-01-01T00:{minute:02d}:00Z" for minute in range(37)]
        request["timestampsUtc"] = times
        request["columns"] = {key: [values[0]] * 37 for key, values in request["columns"].items()}
        request["measurementWindowsSeconds"] = {}
        request["parameters"] = (
            {"eCE": 3, "eCL": 4} if rule == 14 else {"eHE": 3, "eHL": 4} if rule == 15 else {}
        )
        if "outdoorTemperatureReference" in request["unitaryBinding"]:
            request["unitaryBinding"]["outdoorTemperatureReference"]["nominalAllowanceK"] = 1
        for key in ("raw", "unsuppressedConfirmed", "confirmed"):
            expected["result"][key] = [None] * 5 + [False] * 32
        expected["result"]["summary"].update(
            status="pass", reason=None, activeSeconds=2160, coveredSeconds=1860, faultSeconds=0
        )
        trace["timestampUtc"] = times
        trace["state"] = [trace["state"][0]] * 37
        trace["transitionCount"] = [None] * 37
        trace["rawReason"] = ["measurement_warmup"] * 5 + [None] * 32
        trace["operatorSuppression"] = [False] * 37
        trace["heldSeconds"] = [60] * 36 + [0]
        for bank in trace["processedMeans"]:
            value = request["columns"][bank][0]
            trace["processedMeans"][bank] = [
                {"value": None, "ready": False, "reason": "measurement_warmup"}
            ] * 5 + [{"value": value, "ready": True, "reason": None}] * 32
        template = trace["segments"][0]
        segments = []
        for row in range(36):
            segment = copy.deepcopy(template)
            # Explicit row0..4 warmup; row5..35 ready and healthy.
            raw = None if row < 5 else False
            segment.update(
                sourceRow=row,
                raw=raw,
                unsuppressedConfirmed=raw,
                confirmed=raw,
                reason="measurement_warmup" if row < 5 else None,
                activeSeconds=60,
                coveredSeconds=0 if row < 5 else 60,
                faultSeconds=0,
            )
            segments.append(segment)
        trace["segments"] = segments
        save_case(
            f"fc{rule:02d}-defaults",
            data,
            "All optional admitted defaults retained; independent windows300s. "
            "Required explicit station errors remain3/4 for FC14/15. "
            "Constant bank values yield means equal to current values only after300s full "
            "coverage: first5 rows unknown, next32 rows healthy. Mode lastchange-3600 "
            "already exceeds default1800s at0. No test. Healthy raw never starts alarm "
            "confirmation.36 positive60s holds=2160 active; first5 holds300 warmup; "
            "31 covered holds=1860; zero fault. FC08/10 default sqrt10 is positive "
            "so their zero distance is unambiguously false. Other healthy arithmetic "
            "in companion table remains valid at defaults.",
        )
    counter = load_case("fc04-healthy")
    counter["request"]["parameters"] = {}
    save_case(
        "fc04-defaults",
        counter,
        "FC04 has no measurement banks. Fixed full hour3600; default threshold7; "
        "constant state1 yields0>7 false after readiness. Default alarm1800 cannot "
        "change known-false confirmation. Mode-3600 already matured. "
        "Active3660,covered60,fault0; no full-hour completion cut invented.",
    )
    for state, h, c, d in [(3, 0, 100, 100), (4, 0, 100, 20), (5, 0, 0, 20)]:
        data = load_case("fc04-healthy")
        data["request"]["columns"].update(H=[h] * 62, C=[c] * 62, D=[d] * 62)
        obj = {"state": state, "reason": None}
        data["expected"]["trace"]["state"] = [obj] * 62
        for segment in data["expected"]["trace"]["segments"]:
            segment["state"] = obj
        save_case(
            f"fc04-allowed-state-{state}",
            data,
            f"Constant derived state{state},H{h},C{c},D{d},minimum20. "
            "Known state5 counts as known history. No transitions; after3600 count0 "
            ">7 false;active3660,covered60,fault0.",
        )


if __name__ == "__main__":
    main()
