"""No-op type narrowing at admitted pandas Series boundaries; no projections."""

from typing import Any, cast

import pandas as pd


def numeric(value: Any) -> pd.Series:
    return cast(pd.Series, pd.to_numeric(value, errors="coerce"))


def series(value: Any) -> pd.Series:
    return cast(pd.Series, value)


def column(frame: pd.DataFrame, name: str) -> pd.Series:
    return cast(pd.Series, frame[name])
