"""Export one default-parameter handwritten profile per implemented rule."""

import json
from pathlib import Path
import shutil

from packages.cdl.runner import execute
from packages.cdl.transport import case, cards

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[1]

frames = {
    "g36.mzvav.fc01": {
        "discharge_air_static_pressure": 200,
        "discharge_air_static_pressure_setpoint": 250,
        "supply_fan_speed_command": 100,
        "supply_fan_operating_status": 1,
        "zone_group_mode_last_changed_at": 0,
    },
    "g36.mzvav.fc04": {
        "operating_state": 1,
        "supply_fan_operating_status": 1,
        "zone_group_mode_last_changed_at": 0,
    },
    "oba.sensor.flatline": {"sensor_value": 1, "supply_fan_operating_status": 1},
}
profiles = [
    case(
        card,
        "default-profile",
        [{"timestamp": 1767225600 + t, "roles": frames[identifier]} for t in (0, 60)],
        {},
    )
    for identifier, card in cards(ROOT).items()
]
output = PACKAGE / "build/generated/defaults"
result = execute(profiles, output)
assert result["failed"] == result["unsupported"] == 0
rules = PACKAGE / "build/generated/hand-default-exports"
rules.mkdir(parents=True, exist_ok=True)
for identifier in frames:
    for kind in ["", ".execution"]:
        shutil.copy2(
            output / "graphs" / f"{identifier}-default-profile{kind}.jsonld",
            rules / f"{identifier}{kind}.jsonld",
        )
(rules / "default-profiles.json").write_text(
    "[\n" + ",\n".join(json.dumps(p) for p in profiles) + "\n]\n"
)
print(
    "Exported three semantic and three elaborated default profiles; no expected outputs generated"
)
