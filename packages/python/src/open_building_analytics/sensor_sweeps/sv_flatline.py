"""SV-FLATLINE: elapsed trailing span, including a held sample at cutoff.

A gap starts a fresh continuous segment. Humidity and temperature tolerances are
resolved separately before this stage; neither acquires a generic pressure band.
"""

import numpy as np

from .context import SweepContext
from .timeline import false_mask, numeric_history


def masks(context: SweepContext) -> dict:
    width = max(0.0, context.number("flatline_hours", 1)) * 3600.0
    gap = max(0.0, context.number("max_silence_hours", 0.5)) * 3600.0
    result = {}
    for role, values in context.present():
        history, ticks = numeric_history(values, context.poll)
        mask = false_mask(values.index)
        flags = np.zeros(len(history), dtype=bool)
        numeric = history.to_numpy(dtype="float64")
        proof = context.proof.reindex(history.index).fillna(False).to_numpy(dtype=bool)
        segment, left = 0, 0
        for position, tick in enumerate(ticks):
            if position and tick - ticks[position - 1] > gap:
                segment = left = position
            cutoff = tick - width
            while left < position and ticks[left] < cutoff:
                left += 1
            if ticks[segment] > cutoff:
                continue
            window = numeric[left : position + 1]
            if left > segment and ticks[left] > cutoff and ticks[left - 1] <= cutoff:
                window = np.concatenate(([numeric[left - 1]], window))
            span = float(np.max(window) - np.min(window))
            flags[position] = span <= context.profiles[role]["flat_tol"] and bool(proof[position])
        mask.loc[history.index] = flags
        result[role] = mask
    return result
