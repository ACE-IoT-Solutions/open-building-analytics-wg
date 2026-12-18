"""SV-RANGE: strict outside-band test, SI values and point-priority proof.

The midpoint/half-width ordering is deliberate. Present infinities are faults;
NaN is missing. The global range slider is not substituted for per-type keys.
"""

import numpy as np

from .context import SweepContext


def masks(context: SweepContext) -> dict:
    result = {}
    for role, values in context.present():
        profile = context.profiles[role]
        midpoint = (profile["lo"] + profile["hi"]) / 2.0
        radius = (profile["hi"] - profile["lo"]) / 2.0
        radius *= max(context.scale_for(role, "range"), 1e-6)
        outside = ~np.isfinite(values) | (values < midpoint - radius) | (values > midpoint + radius)
        proof = context.proof.reindex(values.index).fillna(False)
        result[role] = values.notna() & outside & proof
    return result
