"""Private primary hydronic gate, whole-column proof priority and row startup.

Witness: Open-FDD16b operational_gate.py129–144,154–159,190–200,225–234,
309–318,337–348,375–420. This is the fixed CW3 gate, not a universal plant gate.
"""

from typing import Any, cast

import numpy as np
import pandas as pd

PUMP_PROOF = (
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "hw-pump-status",
    "chiller_operating_status",
    "compressor_operating_status",
    "pump-speed-feedback",
    "pump-current",
    "chiller_electric_current",
    "chiller_electric_current",
    "pump-power",
    "chiller_electric_power",
    "chilled_water_volume_flow_rate",
    "water-flow",
)
PUMP_COMMAND = ("pump-cmd", "chilled_water_pump_command", "hw-pump-cmd")


def numeric_or_truth(series: pd.Series) -> pd.Series:
    numeric = cast(pd.Series, pd.to_numeric(series, errors="coerce"))
    if numeric.notna().any():
        return numeric.fillna(0).gt(0.05)
    return series.fillna(False).astype(bool)


def hydronic(frame: pd.DataFrame) -> tuple[pd.Series, str]:
    for roles, suffix in ((PUMP_PROOF, ""), (PUMP_COMMAND, " (cmd fallback)")):
        for role in roles:
            if role in frame.columns and frame[role].notna().any():
                return numeric_or_truth(cast(pd.Series, frame[role])).fillna(False), role + suffix
    return pd.Series(False, index=frame.index), "missing_proof_roles"


def startup(active: pd.Series, poll_seconds: float, delay_seconds: float) -> pd.Series:
    if delay_seconds <= 0:
        return active.fillna(False)
    required_rows = max(1, int(np.ceil(delay_seconds / max(poll_seconds, 1.0))))
    on = active.fillna(False).astype(bool)
    groups = on.ne(on.shift()).cumsum()
    elapsed_rows = on.groupby(groups).cumcount() + 1
    return on & elapsed_rows.ge(required_rows)


def gate(frame: pd.DataFrame, poll_seconds: float, parameters: dict) -> tuple[pd.Series, dict]:
    metadata: dict[str, Any] = {
        "gate_kind": "hydronic_flow",
        "gate_applied": False,
        "gate_source": "always",
        "active_sample_count": int(len(frame)),
        "active_coverage_pct": 100.0,
    }
    # This old flag deliberately has different conversion semantics from the
    # resolved require_run_proof switch. Neither is a generic truthiness cast.
    required = bool(int(float(parameters.get("require_operational_gate", 1))))
    if not required:
        metadata["gate_source"] = "disabled"
        return pd.Series(True, index=frame.index), metadata
    active, source = hydronic(frame)
    if source.startswith("missing_proof"):
        metadata.update(
            gate_source=source, missing_proof=True, active_sample_count=0, active_coverage_pct=0.0
        )
        return pd.Series(False, index=frame.index), metadata
    delay = float(parameters.get("startup_delay_min", 10.0)) * 60.0
    active = startup(active, poll_seconds, delay)
    count = int(active.sum())
    coverage = 100.0 * count / max(len(frame), 1)
    metadata.update(
        gate_applied=True,
        gate_source=source,
        active_sample_count=count,
        active_coverage_pct=round(coverage, 1),
        startup_delay_seconds=delay,
    )
    return active.fillna(False), metadata


def equipment_off(metadata: dict, parameters: dict) -> bool:
    if not metadata.get("gate_applied"):
        return False
    minimum = float(parameters.get("minimum_active_coverage_pct", 5.0))
    if int(metadata.get("active_sample_count", 0)) == 0:
        return True
    return float(metadata.get("active_coverage_pct", 100)) < minimum
