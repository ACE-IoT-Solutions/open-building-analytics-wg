"""Explicit structural no-fold and fixed FC06 guard witnesses."""

from expand_szvav_features import load_case, save_case
from expand_szvav_flow import project


def main():
    for rule, prerequisite in [
        (2, "MAT"),
        (3, "MAT"),
        (5, "MAT"),
        (8, "MAT"),
        (10, "MAT"),
        (12, "MAT"),
        (7, "heating"),
        (13, "cooling"),
        (14, "cooling"),
        (15, "heating"),
    ]:
        data = load_case(f"fc{rule:02d}-fault")
        binding = data["request"]["unitaryBinding"]
        if prerequisite == "MAT":
            binding["MATInstalled"] = False
        else:
            binding[prerequisite + "Installed"] = False
            binding["coils"][prerequisite] = {"installed": False}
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
            f"fc{rule:02d}-structural-{prerequisite}",
            data,
            f"Pinned registry structural prerequisite {prerequisite} physically absent. "
            "Static fields remain coherent; all history columns exempt. No-fold produces "
            "null truth/state/banks with structural_unavailable, suppressionnull, "
            "no segments,zero contributions and not_applicable.",
        )
    for label, r, m, truth, reason in [
        ("guard-equality", 18, 16.5, False, None),
        ("guard-below", 17, 18, None, "input_ineligible"),
    ]:
        data = load_case("fc06-healthy")
        for bank, value in [("R", r), ("M", m)]:
            data["request"]["columns"][bank] = [value, value]
            data["expected"]["trace"]["processedMeans"][bank] = [
                {"value": value, "ready": True, "reason": None}
            ] * 2
        project(data, truth, reason)
        save_case(
            "fc06-" + label,
            data,
            "Guard equality R18,O12 gives abs(18-12)=6>=fixed6 true; "
            "M16.5 distance1.5>4.5 false,thermal100*(-1.5/-6)=25,minimum25, "
            "difference0>fixed30 false. Below R17,O12 gives5<6,rawunknown "
            "input_ineligible regardless OR branch. All primitive results exact.",
        )
    data = load_case("fc06-station-true")
    data["request"]["columns"]["OA"] = [8, 8]
    save_case(
        "fc06-station-above100-unclamped",
        data,
        "Guard8>=6 true;distance2>6 false;station100*(8/4)=200 finite,minimum25. "
        "No clamp to100:abs(200-25)=175>30 true. Activecoveredfault60.",
    )


if __name__ == "__main__":
    main()
