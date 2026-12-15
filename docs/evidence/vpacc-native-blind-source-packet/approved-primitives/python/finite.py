"""Pure finite binary64 input conversion; no renderer or SQL semantics."""
from math import isfinite
from numbers import Real
from .errors import CodecError

def finite_number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise CodecError("invalid_number", "Expected finite numerical binary64 input")
    try:
        result = float(value)
    except (OverflowError, ValueError) as failure:
        raise CodecError("invalid_number", "Value cannot be represented as binary64") from failure
    if not isfinite(result):
        raise CodecError("invalid_number", "Expected finite numerical binary64 input")
    return result


