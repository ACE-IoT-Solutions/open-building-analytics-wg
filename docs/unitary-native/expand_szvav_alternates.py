"""Literal symmetric source arms and full-command equality neighbors."""

from expand_szvav_features import load_case, save_case
from expand_szvav_flow import project


def main():
    for rule in (2, 3):
        for kind in ("healthy", "fault", "boundary"):
            data = load_case(f"fc{rule:02d}-{kind}")
            for key, value in [("R", 10), ("O", 20)]:
                data["request"]["columns"][key] = [value, value]
                data["expected"]["trace"]["processedMeans"][key] = [
                    {"value": value, "ready": True, "reason": None}
                ] * 2
            save_case(
                f"fc{rule:02d}-{kind}-other-selection",
                data,
                "ExchangeR20/O10 toR10/O20; errorR=errorO=1. FC02min(9,19)=9 "
                "and FC03max(11,21)=21 preserve corresponding handwritten result "
                "while exercising opposite min/max selected arm. All arithmetic exact.",
            )
    for rule, column, change in [(8, "S", 14.5), (10, "M", 6)]:
        data = load_case(f"fc{rule:02d}-fault")
        data["request"]["columns"][column] = [change, change]
        data["expected"]["trace"]["processedMeans"][column] = [
            {"value": change, "ready": True, "reason": None}
        ] * 2
        save_case(
            f"fc{rule:02d}-negative-absolute-arm",
            data,
            "FC08(14.5-0.5)-20=-6;FC10 6-12=-6. abs(-6)=6>sqrt(3²+4²)=5 "
            "true; alarm0 gives immediate true;activecoveredfault60.",
        )
    for rule, command in [(7, "H"), (13, "C")]:
        data = load_case(f"fc{rule:02d}-fault")
        data["request"]["columns"][command] = [99, 99]
        project(data, False, None)
        save_case(
            f"fc{rule:02d}-full-command-below",
            data,
            f"Temperature fault comparison remains true, but{command}99>=100 false. "
            "Valid own installed command still derives applicable state. True AND false "
            "false;activecovered60,fault0. Base fault already tests inclusive100 equality.",
        )
    data = load_case("fc13-fault")
    data["request"]["columns"]["SP"] = [100, 100]
    save_case(
        "fc13-distinct-cooling-target",
        data,
        "CurrentCSP20 yieldsS22>21 true. Separate inertSP100 must never replaceCSP; "
        "its use would wrongly evaluate22>101 false. ColumnSP is an unknown scalar "
        "sentinel for this rule, not an implicit target alias.",
    )


if __name__ == "__main__":
    main()
