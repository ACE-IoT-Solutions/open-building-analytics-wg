"""Two additive source-hand masks requested by independent semantic review."""

from expand_szvav_features import load_case, save_case


def main():
    for label, total, unavailable_reason in [
        ("missing-total", None, "missing_required_input"),
        ("zero-total", 0, "input_ineligible"),
    ]:
        data = load_case("fc06-station-true")
        request = data["request"]
        request["columns"].update(M=[12, 12], total=[total, total])
        data["expected"]["trace"]["processedMeans"]["M"] = [
            {"value": 12, "ready": True, "reason": None}
        ] * 2
        # All expected truths/reasons/durations are copied from the explicit true
        # base: no fraction or predicate is evaluated by this mechanical expansion.
        save_case(
            "fc06-true-distance-masks-" + label,
            data,
            "W_M=W_R=W_O=0, valid proof1, suppression0, own installed heating100/"
            "cooling0, damper=minimum20 derive state1. R20,O12,M12: shared guard "
            "abs(20-12)=8>=fixed6 true; distanceabs(20-12)=8>abs(12-12)=0 true. "
            + (
                "Selected station total is null: dependent station/minimum fraction "
                "unavailable/missing_required_input. "
                if total is None
                else "Selected station total0 violates positive domain: dependent "
                "station/minimum fraction unavailable/input_ineligible; never divide by zero. "
            )
            + f"Branch-local {unavailable_reason} is masked by true OR unknown=true. "
            "No global row poison: raw/unsuppressedConfirmed/confirmed=[true,true], "
            "rawReason=[null,null]. Alarm/mode delays0 give immediate true at each "
            "actual row. Two rows0,60 have heldSeconds[60,0], one observation segment "
            "with active=covered=fault60; summaryfault/null. All distance/guard "
            "binary64 subtraction and absolute-value primitives exact; fraction "
            "domain/missing readiness is local, no unavailable arithmetic is invented.",
        )


if __name__ == "__main__":
    main()
