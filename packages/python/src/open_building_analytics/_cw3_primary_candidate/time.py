"""Private primary following-hold, confirmation and hours stages.

Open-FDD16b base.py31–84 is the source witness. Standard pandas/NumPy primitives
are used deliberately: their exact reduction/NaT semantics were independently
frozen and observed in cw3-primary-substrate-20261217. No original engine imports.
"""

import numpy as np
import pandas as pd


def held_seconds(index: pd.Index) -> pd.Series | None:
    if not isinstance(index, pd.DatetimeIndex) or len(index) == 0:
        return None
    current = index.to_series()
    elapsed = current.shift(-1).sub(current).dt.total_seconds()
    usable = elapsed.gt(0.0) & elapsed.le(3600.0)
    return elapsed.where(usable, 0.0).fillna(0.0)


def confirm(raw: pd.Series, poll_seconds: float, confirm_seconds: float) -> pd.Series:
    flags = raw.fillna(False).astype(bool)
    if confirm_seconds <= 0:
        return flags
    holds = held_seconds(flags.index)
    if holds is not None:
        times = flags.index.to_series()
        elapsed = times.shift(-1).sub(times).dt.total_seconds()
        previous_gap = elapsed.gt(3600.0).fillna(False).shift(1, fill_value=False).astype(bool)
        changed = flags.ne(flags.shift()) | previous_gap
        group = changed.cumsum()
        contribution = holds.where(flags, 0.0)
        accumulated = contribution.groupby(group).cumsum()
        return flags & accumulated.ge(float(confirm_seconds))
    required = max(1, int(np.ceil(confirm_seconds / max(poll_seconds, 1))))
    groups = flags.ne(flags.shift()).cumsum()
    run_rows = flags.groupby(groups).cumcount() + 1
    return flags & run_rows.ge(required)


def hours(mask: pd.Series, poll_seconds: float) -> float:
    flags = mask.fillna(False).astype(bool)
    holds = held_seconds(flags.index)
    if holds is None:
        return float(flags.sum()) * poll_seconds / 3600.0
    # Each quotient rounds before the reduction. Reassociating changes the source.
    weighted = flags.astype(float) * (holds / 3600.0)
    return float(weighted.sum())
