"""Mechanical copies of explicit hand state/required-input assertions."""

import copy
import json
from expand_szvav_hand import OUT

# Every state in each allowedStates list must retain identical raw predicate truth.
# These source-bound assertions do not classify arbitrary evidence.
STATES = {
    2: [1, 2, 3, 4, 5],
    3: [1, 2, 3, 4, 5],
    5: [1],
    6: [1, 4],
    7: [1],
    8: [2],
    9: [2],
    10: [3],
    11: [3],
    12: [2, 3, 4],
    13: [3, 4],
    14: [1, 2],
    15: [2, 3, 4],
}
COMMANDS = {1: (100, 0, 20), 2: (0, 0, 50), 3: (0, 100, 100), 4: (0, 100, 20), 5: (0, 0, 20)}
# Each listed input has a literal unresolved true-dependent branch in the fault base.
INPUTS = {
    2: ["M", "R", "O"],
    3: ["M", "R", "O"],
    5: ["M", "S"],
    6: ["M", "R", "O", "total", "demand"],
    7: ["S", "SP"],
    8: ["M", "S"],
    9: ["O", "SP"],
    10: ["M", "O"],
    11: ["O", "SP"],
    12: ["M", "S"],
    13: ["S", "CSP"],
    14: ["CE", "CL"],
    15: ["HE", "HL"],
}


def load_case(name):
    return {
        kind: json.loads((OUT / name / f"{kind}.json").read_text())
        for kind in ("request", "expected", "authority")
    }


def save_case(name, data, derivation):
    path = OUT / name
    path.mkdir(parents=True, exist_ok=True)
    data["authority"]["derivation"] = derivation
    # Keep current assertions aligned when inheriting an ancestor envelope.
    data["authority"]["assertedRaw"] = data["expected"]["result"]["raw"]
    data["authority"]["assertedConfirmed"] = data["expected"]["result"]["confirmed"]
    for kind, value in data.items():
        (path / f"{kind}.json").write_text(json.dumps(value, indent=2) + "\n")


def main():
    for rule, states in STATES.items():
        base = load_case(f"fc{rule:02d}-fault")
        for state in states:
            data = copy.deepcopy(base)
            h, c, d = COMMANDS[state]
            data["request"]["columns"].update(H=[h, h], C=[c, c], D=[d, d])
            state_obj = {"state": state, "reason": None}
            data["expected"]["trace"]["state"] = [state_obj, state_obj]
            data["expected"]["trace"]["segments"][0]["state"] = state_obj
            save_case(
                f"fc{rule:02d}-allowed-state-{state}",
                data,
                f"Explicit derived state{state}: H={h},C={c},D={d},minimum20. "
                "Allowed state changes no temperature/current-target predicate. "
                "Fault base arithmetic remains true; alarm0 gives60 fault seconds.",
            )
    for rule, inputs in INPUTS.items():
        base = load_case(f"fc{rule:02d}-fault")
        for column in inputs:
            data = copy.deepcopy(base)
            data["request"]["columns"][column] = [None, None]
            expected = data["expected"]
            trace = expected["trace"]
            for kind in ("raw", "unsuppressedConfirmed", "confirmed"):
                expected["result"][kind] = [None, None]
                trace["segments"][0][kind] = None
            expected["result"]["summary"].update(
                status="not_assessed",
                reason="missing_required_input",
                coveredSeconds=0,
                faultSeconds=0,
            )
            trace["rawReason"] = ["missing_required_input"] * 2
            trace["segments"][0].update(
                reason="missing_required_input", coveredSeconds=0, faultSeconds=0
            )
            if column in trace["processedMeans"]:
                trace["processedMeans"][column] = [
                    {"value": None, "ready": False, "reason": "current_missing"}
                ] * 2
            save_case(
                f"fc{rule:02d}-missing-role-{column}",
                data,
                f"Only {column} is null in the fault base; all other required evidence valid. "
                "Its true-dependent predicate is unresolved; no false AND or true OR masks "
                "this missing operand. FC06 R/O shared guard or both M-dependent thermal "
                "and distance branches unresolved. Missing total/demand leaves false distance "
                "in separate corrected FC06 case below. Active60,covered0,fault0.",
            )
            if rule == 6 and column in ("total", "demand"):
                # Fault-base M12 makes distance true and masks missing fraction.
                # Use explicitly hand-derived healthy-distance M18 instead.
                data["request"]["columns"]["M"] = [18, 18]
                trace["processedMeans"]["M"] = [{"value": 18, "ready": True, "reason": None}] * 2
                save_case(
                    f"fc{rule:02d}-missing-role-{column}",
                    data,
                    f"R20,O12,M18:guard8>=6 true; distance2>6 false. Missing {column} "
                    "makes selected fraction unavailable; false OR unknown unknown. "
                    "Active60,covered0,fault0; missing_required_input.",
                )


if __name__ == "__main__":
    main()
