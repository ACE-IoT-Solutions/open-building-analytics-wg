"""Pinned renderer literal types and cached, handwritten parameter-only RSS operations."""

from dataclasses import dataclass
from functools import lru_cache
from math import isfinite, sqrt
from numbers import Real
from .errors import CodecError
from .numeric import PgNumeric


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


@dataclass(frozen=True)
class SqlLiteral:
    text: str
    kind: str

    @classmethod
    def from_float(cls, value: object) -> "SqlLiteral":
        number = finite_number(value)
        text = str(int(number)) if number.is_integer() else repr(number)
        kind = "numeric"
        if number.is_integer():
            integer = int(number)
            if -(2**31) <= integer < 2**31:
                kind = "integer"
            elif -(2**63) <= integer < 2**63:
                kind = "bigint"
        return cls(text, kind)

    @property
    def numeric(self) -> PgNumeric:
        return PgNumeric.from_text(self.text)


@dataclass(frozen=True)
class ConstantThreshold:
    kind: str
    value: float
    numeric_text: str | None
    literals: tuple[str, ...]


def _integer_operation(value: int, kind: str) -> int:
    bits = 32 if kind == "integer" else 64
    if not -(2 ** (bits - 1)) <= value < 2 ** (bits - 1):
        raise CodecError("integer_out_of_range", "PostgreSQL integer constant arithmetic overflow")
    return value


def rss_threshold(
    error_a: object, error_b: object, fan_rise: object | None = None
) -> ConstantThreshold:
    # Validate before caching: bool/string inputs cannot alias a previously cached number.
    literals = (SqlLiteral.from_float(error_a), SqlLiteral.from_float(error_b))
    if fan_rise is not None:
        literals += (SqlLiteral.from_float(fan_rise),)
    return _rss_cached(literals)


def _square(literal: SqlLiteral) -> tuple[str, PgNumeric | int]:
    if literal.kind == "numeric":
        return "numeric", literal.numeric.mul(literal.numeric)
    return literal.kind, _integer_operation(int(literal.text) ** 2, literal.kind)


@lru_cache(maxsize=512)
def _rss_cached(literals: tuple[SqlLiteral, ...]) -> ConstantThreshold:
    kind_a, a = _square(literals[0])
    kind_b, b = _square(literals[1])
    numeric = None
    value = 0.0
    if isinstance(a, PgNumeric) or isinstance(b, PgNumeric):
        number_a = a if isinstance(a, PgNumeric) else PgNumeric(a, 0)
        number_b = b if isinstance(b, PgNumeric) else PgNumeric(b, 0)
        numeric = number_a.add(number_b).sqrt()
        kind = "numeric"
    else:
        summed_kind = "bigint" if "bigint" in (kind_a, kind_b) else "integer"
        squared = _integer_operation(a + b, summed_kind)
        value = sqrt(float(squared))
        kind = "float8"
    if len(literals) == 3:
        fan = literals[2].numeric
        if numeric is None:
            value += fan.to_float8()
            if not isfinite(value):
                raise CodecError("float_overflow", "PostgreSQL float8 parameter addition overflow")
        else:
            numeric = numeric.add(fan)
    if numeric is not None:
        # Final NUMERIC→float8 boundary occurs once, after the entire RHS.
        value = numeric.to_float8()
    return ConstantThreshold(
        kind, value, numeric.text if numeric is not None else None, tuple(v.text for v in literals)
    )


@dataclass(frozen=True)
class ConfirmationWire:
    minutes: float
    effective_seconds: float
    literal: SqlLiteral


def _wire(value: float, result: float) -> float:
    if not isfinite(result):
        raise CodecError("wire_conversion_overflow", "Canonical-to-wire conversion is not finite")
    if result == 0 and value != 0:
        raise CodecError(
            "wire_conversion_underflow", "Nonzero canonical value rounds to zero on the wire"
        )
    return result


def flow_wire(canonical_m3_per_second: object) -> float:
    value = finite_number(canonical_m3_per_second)
    return _wire(value, value * 1000.0)


def confirmation_wire(canonical_seconds: object) -> ConfirmationWire:
    value = finite_number(canonical_seconds)
    minutes = _wire(value, value / 60.0)
    effective = _wire(minutes, minutes * 60.0)
    return ConfirmationWire(minutes, effective, SqlLiteral.from_float(effective))
