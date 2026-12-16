"""Explicit finite-intermediate, strong-logic and denominator source-hand assertions."""

import copy
from expand_szvav_features import load_case, save_case
from expand_szvav_flow import project

MAX = 1.7976931348623157e308


def main():
    for rule, command in [(7, "H"), (13, "C")]:
        data = load_case(f"fc{rule:02d}-fault")
        data["request"]["columns"].update(S=[None, None])
        data["request"]["columns"][command] = [99, 99]
        data["expected"]["trace"]["processedMeans"]["S"] = [
            {"value": None, "ready": False, "reason": "current_missing"}
        ] * 2
        project(data, False, None)
        save_case(
            f"fc{rule:02d}-false-AND-missing",
            data,
            f"Installed command{command}99 is valid and keeps applicable state, "
            "but99>=100 false. MissingS makes only temperature comparison unknown. "
            "Unknown AND false=false;no missing rawReason;knownfalse confirmation. "
            "Independent S bank still records current_missing. Active=covered60,fault0.",
        )
    for rule, changes, params in [
        (8, {"S": -MAX, "M": 0}, {"fanRise": MAX}),
        (10, {"M": MAX, "O": -MAX}, {}),
        (11, {"SP": -MAX}, {"fanRise": MAX}),
        (12, {"S": -MAX, "M": 0}, {"fanRise": MAX}),
        (14, {"CE": MAX, "CL": -MAX}, {}),
        (15, {"HL": MAX, "HE": -MAX}, {}),
        (6, {"R": MAX, "O": -MAX}, {}),
    ]:
        data = load_case(f"fc{rule:02d}-fault")
        data["request"]["parameters"].update(params)
        for column, value in changes.items():
            data["request"]["columns"][column] = [value, value]
            if column in data["expected"]["trace"]["processedMeans"]:
                data["expected"]["trace"]["processedMeans"][column] = [
                    {"value": value, "ready": True, "reason": None}
                ] * 2
        project(data, None, "arithmetic_unavailable")
        save_case(
            f"fc{rule:02d}-finite-overflow",
            data,
            "All inputs finite, selected banksW0 ready. Ordered subtraction of opposite "
            "MAX magnitudes (or negativeMAX minus fanRiseMAX) overflows. Stop dependent "
            "primitive at nonfinite result:unknown/arithmetic_unavailable;never compare "
            "infinity as a real value. FC06 shared guard abs(MAX-(-MAX)) unavailable "
            "cannot be bypassed by any OR branch. Active60,covered0,fault0.",
        )
    for label, outdoor, m, truth, reason in [
        ("zero-denominator", 0, 18, None, "input_ineligible"),
        ("tiny-denominator-overflow", 5e-324, 18, None, "arithmetic_unavailable"),
        ("tiny-denominator-zero-numerator", 5e-324, 0, False, None),
    ]:
        data = load_case("fc06-healthy")
        request = data["request"]
        expected = data["expected"]
        request["columns"].update(R=[20, 0], O=[12, outdoor], M=[18, m], demand=[0, 0])
        request["measurementWindowsSeconds"].update(R=60, O=60)
        trace = expected["trace"]
        trace["processedMeans"]["R"] = [
            {"value": None, "ready": False, "reason": "measurement_warmup"},
            {"value": 20, "ready": True, "reason": None},
        ]
        trace["processedMeans"]["O"] = [
            {"value": None, "ready": False, "reason": "measurement_warmup"},
            {"value": 12, "ready": True, "reason": None},
        ]
        trace["processedMeans"]["M"] = [
            {"value": 18, "ready": True, "reason": None},
            {"value": m, "ready": True, "reason": None},
        ]
        if m == 0:
            request["measurementWindowsSeconds"]["M"] = 60
            trace["processedMeans"]["M"] = [
                {"value": None, "ready": False, "reason": "measurement_warmup"},
                {"value": 18, "ready": True, "reason": None},
            ]
        # Add a third observation so the denominator edge contributes held duration.
        request["timestampsUtc"].append("1970-01-01T00:02:00Z")
        for values in request["columns"].values():
            values.append(values[-1])
        # At120 R/O means follow60 evidence; separation tiny or zero -> ineligible.
        for key, value in [("R", 0), ("O", outdoor), ("M", m)]:
            trace["processedMeans"][key].append({"value": value, "ready": True, "reason": None})
        for key in ("raw", "unsuppressedConfirmed", "confirmed"):
            expected["result"][key] = [None, truth, None]
        expected["result"]["summary"].update(
            status="not_assessed" if truth is None else "fault" if truth else "pass",
            reason=reason,
            activeSeconds=120,
            coveredSeconds=60 if truth is not None else 0,
            faultSeconds=60 if truth else 0,
        )
        trace.update(
            timestampUtc=request["timestampsUtc"],
            state=[{"state": 1, "reason": None}] * 3,
            transitionCount=[None] * 3,
            heldSeconds=[60, 60, 0],
            operatorSuppression=[False] * 3,
            rawReason=["measurement_warmup", reason, "input_ineligible"],
        )
        template = trace["segments"][0]
        first = copy.deepcopy(template)
        first.update(
            raw=None,
            unsuppressedConfirmed=None,
            confirmed=None,
            reason="measurement_warmup",
            coveredSeconds=0,
            faultSeconds=0,
        )
        second = copy.deepcopy(template)
        second.update(
            sourceRow=1,
            raw=truth,
            unsuppressedConfirmed=truth,
            confirmed=truth,
            reason=reason,
            coveredSeconds=60 if truth is not None else 0,
            faultSeconds=60 if truth else 0,
        )
        trace["segments"] = [first, second]
        save_case(
            "fc06-" + label,
            data,
            "At0 R/O windows60 incomplete. At60 meansR20/O12 from[0,60),currentR0 "
            f"currentO{outdoor},currentM{m}. Shared guard8>=6 true. "
            + (
                "M18:distance2>6 false. Thermal numerator18; denominator0 gives "
                "input_ineligible, positive minimum subnormal denominator yields division "
                "overflow arithmetic_unavailable."
                if m == 18
                else "Mmean18/currentM0:distance2>6 false; current numerator0/tiny=0 "
                "is finite exactly. No epsilon refusal;minimum0;fractiondifference0>30 false;OR false. "
            )
            + "At120 guardmeanR0/Otiny has separation<6,rawunknown/input_ineligible; "
            "final row contributes0 and cannot replace interval summary reasons.",
        )


if __name__ == "__main__":
    main()
