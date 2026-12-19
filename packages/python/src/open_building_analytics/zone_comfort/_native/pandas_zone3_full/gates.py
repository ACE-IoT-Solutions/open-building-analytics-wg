"""Zone conditional gate owner; no sensor-sweep proof gate is borrowed."""

from typing import Any

import numpy as np
import pandas as pd

from ..pandas_zone3.occupancy import occupied


def resolve(frame, parameters, poll, enabled):
    meta = dict(
        gate_kind="conditional",
        gate_applied=False,
        gate_source="always",
        active_sample_count=int(len(frame)),
        active_coverage_pct=100.0,
    )
    require = bool(int(float(parameters.get("require_operational_gate", 1))))
    if not enabled or not require:
        meta["gate_source"] = "disabled"
        return pd.Series(True, index=frame.index), meta
    active, source = occupied(frame, parameters)
    if source.startswith("ungated"):
        meta["gate_source"] = source
        return pd.Series(True, index=frame.index), meta
    delay = float(parameters.get("startup_delay_min", 0.0)) * 60.0
    if delay <= 0:
        active = active.fillna(False)
    else:
        rows = max(1, int(np.ceil(delay / max(poll, 1.0))))
        on: Any = active.fillna(False).astype(bool)
        groups = (on != on.shift()).cumsum()
        active = on & (on.groupby(groups).cumcount() + 1 >= rows)
    count = int(active.sum())
    meta.update(
        gate_applied=True,
        gate_source=source,
        active_sample_count=count,
        active_coverage_pct=round(100.0 * count / max(len(frame), 1), 1),
        startup_delay_seconds=delay,
    )
    return active.fillna(False), meta


def off(meta, parameters):
    if not meta.get("gate_applied"):
        return False
    minimum = float(parameters.get("minimum_active_coverage_pct", 5.0))
    if int(meta.get("active_sample_count", 0)) == 0:
        return True
    return float(meta.get("active_coverage_pct", 100)) < minimum
