"""MIT: expand only the closed-form hand recipes; never import a detector."""

import argparse
import copy
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def expand(recipe: dict[str, Any], rows: int, sample: int) -> tuple[dict, dict]:
    """Translate clock by one day per sample; expand the stated prefix formulas."""
    assert rows in (2000, 100000) and 0 <= sample <= 100000
    delta = sample * 86400
    request = copy.deepcopy(recipe["requestConstants"])
    constants = request["columns"]
    constants["mode"] += delta
    request["columns"] = {key: [value] * rows for key, value in constants.items()}
    params = request["parameters"]
    if params["testModeStartedAt"] >= 0:
        params["testModeStartedAt"] += delta
    start = datetime(1970, 1, 1, tzinfo=UTC) + timedelta(seconds=delta)
    timestamps = [
        (start + timedelta(seconds=60 * i)).isoformat().replace("+00:00", "Z") for i in range(rows)
    ]
    request["timestampsUtc"] = timestamps
    ready = recipe["readyIndex"]
    state = {"state": recipe["state"], "reason": None}
    truth = [None] * ready + [False] * (rows - ready)
    warm = "transition_history_warmup" if ready == 60 else "measurement_warmup"
    reasons = [warm] * ready + [None] * (rows - ready)
    means = {}
    for key in request["measurementWindowsSeconds"]:
        means[key] = [
            {"value": None, "ready": False, "reason": "measurement_warmup"}
            if i < 5
            else {"value": constants[key], "ready": True, "reason": None}
            for i in range(rows)
        ]
    segments = []
    for i in range(rows - 1):
        cuts = [(0, "observation")]
        for cut in recipe["cuts"]:
            offset = cut["seconds"] - 60 * i
            if 0 < offset < 60:
                cuts.append((offset, cut["event"]))
        cuts.append((60, "end"))
        for (left, event), (right, _) in zip(cuts, cuts[1:]):
            duration = right - left
            segments.append(
                {
                    "sourceRow": i,
                    "startOffsetSeconds": left,
                    "endOffsetSeconds": right,
                    "event": event,
                    "state": state.copy(),
                    "raw": truth[i],
                    "unsuppressedConfirmed": truth[i],
                    "confirmed": truth[i],
                    "operatorSuppression": False,
                    "reason": reasons[i],
                    "activeSeconds": duration,
                    "coveredSeconds": duration if i >= ready else 0,
                    "faultSeconds": 0,
                }
            )
    expected = {
        "transportId": request["transportId"],
        "policyId": request["policyId"],
        "ruleId": recipe["ruleId"],
        "equipmentId": request["equipmentId"],
        "result": {
            "policyId": request["policyId"],
            "raw": truth,
            "unsuppressedConfirmed": truth.copy(),
            "confirmed": truth.copy(),
            "summary": {
                "status": "pass",
                "reason": None,
                "activeSeconds": 60 * (rows - 1),
                "coveredSeconds": 60 * (rows - 1 - ready),
                "faultSeconds": 0,
            },
        },
        "trace": {
            "timestampUtc": timestamps,
            "state": [state.copy() for _ in range(rows)],
            "processedMeans": means,
            "transitionCount": [None] * 60 + [0] * (rows - 60) if ready == 60 else [None] * rows,
            "rawReason": reasons,
            "operatorSuppression": [False] * rows,
            "heldSeconds": [60] * (rows - 1) + [0],
            "segments": segments,
        },
    }
    return request, expected


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe")
    parser.add_argument("--rows", type=int, choices=(2000, 100000), required=True)
    parser.add_argument("--sample", type=int, default=0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    recipes = json.loads((HERE / "recipes.json").read_text())["recipes"]
    recipe = next(item for item in recipes if item["id"] == args.recipe)
    request, expected = expand(recipe, args.rows, args.sample)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [("request", request), ("expected", expected)]:
        (args.output / f"{name}.json").write_text(json.dumps(value, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
