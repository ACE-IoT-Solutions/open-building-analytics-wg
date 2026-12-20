"""Lossless observation projections; never repairs a result from expected data."""

import math
import struct
from typing import Any


def type_name(value):
    return type(value).__module__ + "." + type(value).__qualname__


def pandas_name(value, pd):
    """Use the contract's public pandas names, preserving unknown subclass identity."""
    for cls in (pd.Series, pd.DatetimeIndex, pd.RangeIndex, pd.Index):
        if type(value) is cls:
            return "pandas." + cls.__name__
    return type_name(value)


def scalar(value, pd, np):
    if value is None:
        return dict(kind="none", sourceClass=type_name(value))
    if value is pd.NA or value is pd.NaT:
        return dict(kind="missing", sourceClass=type_name(value))
    if isinstance(value, (bool, np.bool_)):
        return dict(kind="boolean", value=bool(value), sourceClass=type_name(value))
    if isinstance(value, (int, np.integer)):
        return dict(kind="integer", decimal=str(int(value)), sourceClass=type_name(value))
    if isinstance(value, (float, np.floating)):
        body = value.tobytes().hex() if isinstance(value, np.generic) else None
        return dict(
            kind="floating",
            binary64=struct.pack(">d", float(value)).hex(),
            nativeBytes=body,
            dtype=str(value.dtype) if body is not None else None,
            sourceClass=type_name(value),
        )
    if isinstance(value, str):
        return dict(kind="string", value=value, sourceClass=type_name(value))
    if isinstance(value, (pd.Timestamp, pd.Timedelta)):
        return dict(
            kind="temporal-scalar",
            value=str(value),
            sourceClass=type_name(value),
            unit=value.unit,
            raw=value.asm8.view("i8").item(),
        )
    raise TypeError("Unowned observation scalar: " + type_name(value))


def tree(value, pd, np):
    if isinstance(value, dict):
        return dict(
            kind="mapping",
            sourceClass=type_name(value),
            entries=[dict(key=tree(k, pd, np), value=tree(v, pd, np)) for k, v in value.items()],
        )
    if isinstance(value, (tuple, list)):
        return dict(
            kind="sequence", sourceClass=type_name(value), values=[tree(v, pd, np) for v in value]
        )
    return scalar(value, pd, np)


def index(value, pd, np):
    result: dict[str, Any] = dict(
        sourceClass=pandas_name(value, pd), dtype=str(value.dtype), name=tree(value.name, pd, np)
    )
    if isinstance(value, pd.DatetimeIndex):
        tz = value.tz
        result.update(
            kind="datetime-storage",
            unit=value.unit,
            ticks=[str(int(x)) for x in value.asi8],
            timezone=None if tz is None else str(tz),
            provider=None if tz is None else type_name(tz),
            providerKey=None if tz is None else getattr(tz, "key", None),
        )
    else:
        result.update(kind="plain-storage", labels=[tree(x, pd, np) for x in value])
    return result


def series(value, pd, np):
    if value is None:
        return None
    return dict(
        sourceClass=pandas_name(value, pd),
        dtype=str(value.dtype),
        name=tree(value.name, pd, np),
        index=index(value.index, pd, np),
        values=[tree(x, pd, np) for x in value.array],
        valueEnumeration="Series.array storage scalars",
        storageDtype=str(value.to_numpy().dtype),
    )


def masks(value, pd, np):
    if value is None:
        return None
    result = []
    for cell in value.tolist():
        if cell is None or cell is pd.NA or cell is pd.NaT:
            result.append(None)
        elif isinstance(cell, (bool, np.bool_)):
            result.append(bool(cell))
        elif isinstance(cell, (float, np.floating)) and math.isnan(float(cell)):
            result.append(None)
        else:
            raise TypeError("Nonmissing original mask cell is not Boolean")
    return result


def result(actual, body, request, pd, np):
    return dict(
        source16=body,
        source16Typed=tree(body, pd, np),
        callerClock=request["clock"],
        raw=masks(actual.raw_fault, pd, np),
        confirmed=masks(actual.confirmed_fault, pd, np),
        rawSeries=series(actual.raw_fault, pd, np),
        confirmedSeries=series(actual.confirmed_fault, pd, np),
        plotSeries={key: series(value, pd, np) for key, value in actual.plot_series.items()},
        debug=None
        if actual.debug is None
        else dict(
            sourceClass=type_name(actual.debug),
            columns=[tree(x, pd, np) for x in actual.debug.columns],
            index=index(actual.debug.index, pd, np),
            dtypes=[str(x) for x in actual.debug.dtypes],
            series={str(k): series(actual.debug[k], pd, np) for k in actual.debug.columns},
            attributes=tree(actual.debug.attrs, pd, np),
        ),
    )
