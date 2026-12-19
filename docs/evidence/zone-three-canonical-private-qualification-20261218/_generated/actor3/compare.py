"""Full logical19 and typed sidecars, preserving bool/number and binary64 distinctions."""

import math
import struct


def strict(actual, expected, path=""):
    assert type(actual) is type(expected), (path, type(actual), type(expected))
    if type(actual) is float:
        assert struct.pack(">d", actual) == struct.pack(">d", expected), path
    elif type(actual) is dict:
        assert actual.keys() == expected.keys(), (path, actual.keys(), expected.keys())
        for key in expected:
            strict(actual[key], expected[key], path + "/" + key)
    elif type(actual) is list:
        assert len(actual) == len(expected), path
        for i, (a, b) in enumerate(zip(actual, expected)):
            strict(a, b, path + "/" + str(i))
    else:
        assert actual == expected, (path, actual, expected)


def index_side(index):
    return dict(
        className=type(index).__module__.split(".")[0] + "." + type(index).__name__,
        dtype=str(index.dtype),
        name=index.name,
        labels=[str(x) for x in index],
    )


def series_side(series, index, unit=None):
    assert series.index.equals(index)
    assert type(series.index) is type(index)
    assert series.index.dtype == index.dtype
    assert series.index.name == index.name
    assert str(getattr(series.index, "tz", None)) == str(getattr(index, "tz", None))
    assert list(series.index.asi8) == list(index.asi8)
    result = dict(dtype=str(series.dtype), name=series.name, index="input")
    if unit is not None:
        result["unit"] = unit
    return result


def check(actual, hand, index):
    logical = dict(actual)
    side = dict(index=index_side(index), raw=None, confirmed=None, plots={}, debug=actual["debug"])
    for key, sidekey in [("raw_fault", "raw"), ("confirmed_fault", "confirmed")]:
        if actual[key] is not None:
            logical[key] = actual[key].tolist()
            side[sidekey] = series_side(actual[key], index)
    logical["plot_series"] = {}
    for role, series in actual["plot_series"].items():
        # Expected logical plots use None for semantic missing. Preserve typed original in pickle.
        logical["plot_series"][role] = [
            None if isinstance(v, float) and math.isnan(v) else v for v in series.tolist()
        ]
        units = series.attrs.get("role_units", {})
        assert role in units, (role, "plot Series lacks actual canonical unit metadata")
        side["plots"][role] = series_side(series, index, units[role])
    strict(logical, hand["expected19"], hand["id"] + "/logical19")
    strict(side, hand["expectedSidecars"], hand["id"] + "/sidecars")
