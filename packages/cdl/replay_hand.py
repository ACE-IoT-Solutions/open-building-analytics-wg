"""Replay preserved literal hand oracles without calculating expected outputs."""

import json
from pathlib import Path

from packages.cdl.runner import execute
from packages.cdl.transport import case, cards

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[1]
registry = cards(ROOT)
bundle = []
for name, provenance in [
    ("hand-oracles.json", "pre-full-implementation-hand-oracle"),
    ("supplement-oracles.json", "post-initial-prototype-hand-supplement"),
]:
    for hand in json.loads((PACKAGE / name).read_text())["cases"]:
        overrides = hand["params"].copy()
        if overrides.get("testModeStartedAt") == "epoch+60":
            overrides["testModeStartedAt"] = 1767225660
        frames = []
        for index, second in enumerate(hand["seconds"]):
            roles = {"supply_fan_operating_status": 1, "zone_group_mode_last_changed_at": 0}
            if hand["rule"].endswith("fc04"):
                roles["operating_state"] = hand["state"][index]
            else:
                roles.update(
                    discharge_air_static_pressure=hand["pressure"][index],
                    discharge_air_static_pressure_setpoint=hand["setpoint"],
                    supply_fan_speed_command=hand["fanCommand"],
                )
            frames.append({"timestamp": 1767225600 + second, "roles": roles})
        value = case(
            registry[hand["rule"]],
            hand["id"],
            frames,
            overrides,
            {key: hand[key] for key in ["raw", "confirmed", "summary"]},
        )
        value["source"] = provenance
        bundle.append(value)
result = execute(bundle, PACKAGE / "build/generated/hand")
assert len(result["cases"]) == 5 and result["failed"] == result["unsupported"] == 0
print("All five preserved literal hand oracles pass the admission candidate")
