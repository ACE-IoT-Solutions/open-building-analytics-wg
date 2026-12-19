"""Lossless owned label/index evidence for trusted original result objects."""

import struct

from .integers import integer_text


def scalar_record(value, pd, np):
    if value is None:
        return {"kind": "null"}
    if value is pd.NaT:
        return {"kind": "NaT"}
    if value is pd.NA:
        return {"kind": "pd.NA"}
    if isinstance(value, (bool, np.bool_)):
        return {"kind": "boolean", "value": bool(value)}
    if isinstance(value, (int, np.integer)):
        return {
            "kind": "integer",
            "decimal": integer_text(value if isinstance(value, int) else int(value)),
        }
    if isinstance(value, (float, np.floating)):
        return {"kind": "binary64", "bits": struct.pack(">d", float(value)).hex()}
    if isinstance(value, str):
        return {"kind": "string", "value": value}
    raise TypeError("Unclaimed actual index scalar type " + type(value).__name__)


def index_record(index, pd, np):
    if isinstance(index, pd.DatetimeIndex):
        return dict(
            kind="datetime",
            unit=index.unit,
            timezone=str(index.tz) if index.tz else None,
            dtype=str(index.dtype),
            ticks=[integer_text(int(t)) for t in index.asi8],
            name=scalar_record(index.name, pd, np),
        )
    return dict(
        kind="non_datetime",
        dtype=str(index.dtype),
        values=[scalar_record(v, pd, np) for v in index.tolist()],
        name=scalar_record(index.name, pd, np),
    )
