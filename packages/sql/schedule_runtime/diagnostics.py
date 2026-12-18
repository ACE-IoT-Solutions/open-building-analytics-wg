"""Opt-in private typed observations; no scientific arithmetic or default user-data logging."""

from contextlib import contextmanager
from decimal import Decimal
import json
import logging
import os
import struct

LOGGER = logging.getLogger("oba_schedule_sql.native")
_STREAM = None


def bits(value):
    return None if value is None else struct.pack(">d", value).hex()


def typed(value):
    if value is None:
        return {"kind": "null"}
    if type(value) is bool:
        return {"kind": "boolean", "value": value}
    if type(value) is float:
        return {"kind": "binary64", "bits": bits(value)}
    if type(value) is int:
        return {"kind": "integer", "text": str(value)}
    if type(value) is str:
        return {"kind": "string", "value": value}
    if type(value) is bytes:
        return {"kind": "bytes", "hex": value.hex()}
    if type(value) is Decimal:
        parts = value.as_tuple()
        return {
            "kind": "decimal",
            "sign": parts.sign,
            "digits": list(parts.digits),
            "exponent": parts.exponent,
        }
    if type(value) in (list, tuple):
        return {"kind": "array", "values": [typed(item) for item in value]}
    if type(value) is dict:
        return {
            "kind": "object",
            "entries": [{"name": name, "value": typed(item)} for name, item in value.items()],
        }
    return {
        "kind": "unsupported-native-type",
        "type": type(value).__module__ + "." + type(value).__qualname__,
    }


def event(phase, value):
    if _STREAM is None:
        return
    # Custody is independent of ordinary logging controls/handlers and fails closed.
    raw = (
        json.dumps(
            dict(phase=phase, value=typed(value)),
            ensure_ascii=True,
            allow_nan=False,
            separators=(",", ":"),
        )
        + "\n"
    )
    _STREAM.write(raw)
    _STREAM.flush()
    os.fsync(_STREAM.fileno())


@contextmanager
def capture(path):
    """Explicit per-CLI-process custody file. Not a concurrent SDK logging interface."""
    global _STREAM
    if _STREAM is not None:
        raise RuntimeError("A private schedule capture is already active")
    stream = path.open("x", encoding="ascii")
    _STREAM = stream
    try:
        yield stream
    finally:
        _STREAM = None
        stream.close()


def fetched(backend, sql, parameters, names, native_rows):
    # Called immediately after fetchall, before dict conversion, membership/type/bit assertions.
    event(
        "native-fetch-first",
        dict(backend=backend, sql=sql, parameters=parameters, columns=names, rows=native_rows),
    )


def decimal_parts(text):
    if text is None:
        return None
    mantissa, _, exponent = text.lower().partition("e")
    whole, _, fraction = mantissa.partition(".")
    return {"coefficient": whole + fraction, "scale": len(fraction) - int(exponent or "0")}


def parameters(source, seeds, native_seeds, division, effective, literals, zone_limit):
    if _STREAM is None:
        return
    event(
        "native-parameter-preparation",
        dict(
            sourceId=source,
            seedBinary64={name: bits(value) for name, value in seeds.items()},
            nativeFetchedSeedBinary64={name: bits(value) for name, value in native_seeds.items()},
            dividedConfirmMinutesBinary64=bits(division),
            effectiveConfirmBinary64=bits(effective),
            zoneLimitBinary64=bits(zone_limit),
            sourceLiterals={
                name: dict(text=value, decimal=decimal_parts(value))
                for name, value in literals.items()
            },
        ),
    )
