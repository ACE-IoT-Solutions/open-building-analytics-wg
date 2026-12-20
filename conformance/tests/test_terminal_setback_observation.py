"""Public nominal labels preserve storage types; publication remains warning free."""

import warnings

import numpy as np
import pandas as pd

from conformance.terminal_setback_typed import pandas_name, series, type_name
from open_building_analytics.terminal_setback.evidence import intervals


def test_public_nominal_labels_preserve_unknown_subclasses():
    class SpecializedSeries(pd.Series):
        pass

    ordinary = pd.Series([True], index=pd.date_range("2026-01-01", periods=1))
    observed = series(ordinary, pd, np)
    assert isinstance(observed, dict)
    assert observed["sourceClass"] == "pandas.Series"
    observed_index = observed["index"]
    assert isinstance(observed_index, dict)
    assert observed_index["sourceClass"] == "pandas.DatetimeIndex"
    assert observed["dtype"] == "bool"
    specialized = SpecializedSeries([True])
    assert pandas_name(specialized, pd) == type_name(specialized)


def test_disjoint_intervals_publish_without_implicit_object_downcasting():
    mask = pd.Series([True, False, True], index=pd.date_range("2026-01-01", periods=3, freq="5min"))
    with warnings.catch_warnings():
        warnings.simplefilter("error", FutureWarning)
        actual = intervals(mask, 300)
    assert [row["count"] for row in actual] == [1, 1]
    # Forward hold: the first sample owns 300 seconds; the final sample owns none.
    assert [row["duration"] for row in actual] == [0.0833, 0.0]
    assert [row["first"] for row in actual] == ["2026-01-01 00:00:00", "2026-01-01 00:10:00"]
