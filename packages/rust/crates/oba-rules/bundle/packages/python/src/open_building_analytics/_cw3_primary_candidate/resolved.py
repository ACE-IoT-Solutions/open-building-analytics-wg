"""Private resolved run-proof stage, independently distinct from physical gate.

Original16b run_proof.json/source run_proof.py280–337. Feeder/model proof resolution
is an explicit caller-supplied operating_status column/marker, never inferred here.
"""

from collections.abc import Mapping
from typing import Any, cast

import pandas as pd

OWN_STATUS = (
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "chiller_operating_status",
    "compressor_operating_status",
)
OWN_COMMAND = (
    "supply_fan_command",
    "chilled_water_pump_command",
    "condenser_water_pump_command",
    "cooling_tower_fan_command",
)


def enabled(parameters: Mapping[str, Any]) -> bool:
    value = parameters.get("require_run_proof", parameters.get("require_operational_gate", 1.0))
    try:
        return float(value) >= 0.5
    except (TypeError, ValueError):
        return True


def derive(frame: pd.DataFrame) -> tuple[pd.Series | None, str]:
    if "operating_status" in frame.columns and frame["operating_status"].notna().any():
        return cast(
            pd.Series, pd.to_numeric(frame["operating_status"], errors="coerce")
        ), "operating_status"
    if frame.attrs.get("run_proof_resolved"):
        return None, ""
    for role in OWN_STATUS + OWN_COMMAND:
        if role in frame.columns and frame[role].notna().any():
            return cast(pd.Series, pd.to_numeric(frame[role], errors="coerce")), role
    return None, ""


def on(series: pd.Series) -> pd.Series:
    return series.fillna(0).gt(0.05)
