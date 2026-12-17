"""Private exact CW3 plot ownership, no invented thermodynamic stations.

Witness16b runner334–362,375–443. CW3 always has the same required water-temperature
role, so only its temperature companions and motor lane branches are applicable.
"""

from typing import cast

import pandas as pd

from .predicates import WATER

COMPANIONS = (
    "outdoor_air_intake_damper_position_command",
    "cooling_valve_position_command",
    "heating_valve_position_command",
    "terminal_unit_heating_valve_position_command",
)
STATUS = (
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "hw-pump-status",
    "compressor_operating_status",
    "chiller_operating_status",
)
COMMANDS = (
    "supply_fan_command",
    "return_fan_command",
    "chilled_water_pump_command",
    "hw-pump-cmd",
    "pump-cmd",
    "cooling_tower_fan_command",
    "cooling_tower_fan_command",
)


def series(frame: pd.DataFrame) -> dict[str, pd.Series]:
    output = {}
    if WATER in frame.columns and frame[WATER].notna().any():
        output[WATER] = cast(pd.Series, frame[WATER])
    if WATER in output:
        for role in COMPANIONS:
            if role in frame.columns and frame[role].notna().any():
                output[role] = cast(pd.Series, frame[role])
    if not output:
        return output
    for role in STATUS:
        if role in frame.columns and frame[role].notna().any():
            output[role] = cast(pd.Series, frame[role])
            return output
    for role in COMMANDS:
        if role in frame.columns and frame[role].notna().any():
            command = cast(pd.Series, pd.to_numeric(frame[role], errors="coerce")).astype(float)
            output["motor-on"] = command.fillna(0).gt(0.05).astype(int)
            return output
    return output
