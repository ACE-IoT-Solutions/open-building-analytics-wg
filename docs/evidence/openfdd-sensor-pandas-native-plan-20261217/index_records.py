"""Lossless owned label/index evidence for trusted original result objects."""
import math
import struct


def scalar_record(value, pd, np):
    if value is None:
        return {'kind':'null'}
    if value is pd.NaT:
        return {'kind':'NaT'}
    if value is pd.NA:
        return {'kind':'pd.NA'}
    if isinstance(value, (bool, np.bool_)):
        return {'kind':'boolean','value':bool(value)}
    if isinstance(value, (int, np.integer)):
        return {'kind':'integer','decimal':str(value)}
    if isinstance(value, (float, np.floating)):
        return {'kind':'binary64','bits':struct.pack('>d',float(value)).hex()}
    if isinstance(value, str):
        return {'kind':'string','value':value}
    raise TypeError('Unclaimed actual index scalar type '+type(value).__name__)


def index_record(index, pd, np):
    if isinstance(index, pd.DatetimeIndex):
        return dict(kind='datetime', unit=index.unit, timezone=str(index.tz) if index.tz else None,
                    dtype=str(index.dtype), ticks=[str(int(t)) for t in index.asi8],
                    name=scalar_record(index.name, pd, np))
    return dict(kind='non_datetime',dtype=str(index.dtype),
                values=[scalar_record(v,pd,np) for v in index.tolist()],
                name=scalar_record(index.name,pd,np))


def result_indices(actual, pd, np):
    return dict(raw=index_record(actual.raw_fault.index,pd,np) if actual.raw_fault is not None else None,
                confirmed=index_record(actual.confirmed_fault.index,pd,np)
                    if actual.confirmed_fault is not None else None,
                plots={k:index_record(v.index,pd,np) for k,v in actual.plot_series.items()},
                debug=index_record(actual.debug.index,pd,np) if actual.debug is not None else None)
