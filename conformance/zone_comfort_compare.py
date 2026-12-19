"""Full typed19 comparison for later installed reports; no candidate imports."""

import math
import struct
from typing import Any


def strict(actual, expected, path=""):
    if type(actual) is not type(expected):
        raise AssertionError(path + ": type differs")
    if type(actual) is float:
        if struct.pack(">d", actual) != struct.pack(">d", expected):
            raise AssertionError(path + ": bits differ")
    elif type(actual) is dict:
        if actual.keys() != expected.keys():
            raise AssertionError(path + ": keys differ")
        for key in expected:
            strict(actual[key], expected[key], path + "/" + key)
    elif type(actual) is list:
        if len(actual) != len(expected):
            raise AssertionError(path + ": length differs")
        for i, (a, b) in enumerate(zip(actual, expected)):
            strict(a, b, path + "/" + str(i))
    elif actual != expected:
        raise AssertionError(path + ": value differs")


def compare(actual, expected, index):
    body = dict(actual)
    side: dict[str, Any] = dict(
        index=dict(
            className=type(index).__module__.split(".")[0] + "." + type(index).__name__,
            dtype=str(index.dtype),
            name=index.name,
            labels=[str(x) for x in index],
        ),
        raw=None,
        confirmed=None,
        plots={},
        debug=actual["debug"],
    )

    def series_side(series):
        assert type(series.index) is type(index)
        assert series.index.equals(index) and series.index.dtype == index.dtype
        assert series.index.name == index.name and list(series.index.asi8) == list(index.asi8)
        return dict(dtype=str(series.dtype), name=series.name, index="input")

    for key, label in [("raw_fault", "raw"), ("confirmed_fault", "confirmed")]:
        if actual[key] is not None:
            body[key] = actual[key].tolist()
            side[label] = series_side(actual[key])
    body["plot_series"] = {}
    for role, series in actual["plot_series"].items():
        body["plot_series"][role] = [
            None if type(v) is float and math.isnan(v) else v for v in series.tolist()
        ]
        info = series_side(series)
        info["unit"] = series.attrs["role_units"][role]
        side["plots"][role] = info
    strict(body, expected["expected19"], "/complete19")
    strict(side, expected["expectedSidecars"], "/typedSidecars")
