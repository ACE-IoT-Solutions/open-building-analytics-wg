"""SV-SPIKE: adjacent valid-sample jump within the declared silence bound."""

import numpy as np
import pandas as pd

from .context import SweepContext
from .duration import series_seconds
from .timeline import false_mask


def masks(context: SweepContext) -> dict:
    required = (
        context.number("require_run_proof", context.number("require_operational_gate", 1)) >= 0.5
    )
    coverage = 100.0 * float(context.proof.mean()) if len(context.proof) else 0.0
    enough = not required or coverage >= context.number("minimum_active_coverage_pct", 5)
    cap = context.number("max_silence_hours", 0.5) * 3600.0
    result = {}
    for role, values in context.present():
        threshold = context.profiles[role]["spike_delta"] * context.scale_for(role, "spike")
        history = values.dropna().sort_index(kind="mergesort")
        mask = false_mask(values.index)
        if len(history) > 1:
            jumps = history.diff().abs()
            eligible = (
                series_seconds(history.index.to_series().diff()) <= cap
                if isinstance(history.index, pd.DatetimeIndex)
                else context.poll <= cap
            )
            jumps = jumps.where(eligible, np.nan)
            flags = jumps.gt(threshold).fillna(False)
            if required:
                flags &= context.proof.reindex(history.index).fillna(False)
                if not enough:
                    flags[:] = False
            mask.loc[history.index] = flags.to_numpy()
        result[role] = mask
    return result
