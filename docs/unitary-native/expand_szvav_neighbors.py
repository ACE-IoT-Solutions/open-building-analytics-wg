"""Explicit binary64 tie and adjacent representable predicate witnesses."""

from expand_szvav_features import load_case, save_case
from expand_szvav_flow import project


def main():
    for label, m, truth, derivation in [
        (
            "rounded-tie",
            5.999999999999999,
            False,
            "M=0x1.7ffffffffffffp+2 is one binary64 predecessor of6. Exact M+3 lies "
            "halfway between9 and its predecessor; nearest-even rounds to "
            "9=0x1.2000000000000p+3. Thus rounded9<min(19,9)=9 false. "
            "Algebraically rewriting toM<6 would incorrectly produce true.",
        ),
        (
            "below-rounded-tie",
            5.999999999999998,
            True,
            "M=0x1.7fffffffffffep+2 is two binary64 steps below6. M+3 is exactly "
            "0x1.1ffffffffffffp+3, predecessor of9. Thus predecessor9<9 true. "
            "No epsilon merges this input with the rounded-tie neighbor.",
        ),
    ]:
        data = load_case("fc02-boundary")
        data["request"]["columns"]["M"] = [m, m]
        data["expected"]["trace"]["processedMeans"]["M"] = [
            {"value": m, "ready": True, "reason": None}
        ] * 2
        project(data, truth, None)
        save_case(
            "fc02-" + label,
            data,
            derivation + " W0,mode/alarm0;activecovered60,fault" + ("60." if truth else "0."),
        )


if __name__ == "__main__":
    main()
