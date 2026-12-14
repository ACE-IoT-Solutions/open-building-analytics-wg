"""Idiomatic exact decimal primitives matching the pinned PG17 source profile.

No PostgreSQL process, generic expression interpreter or FDD predicate is called.
Scale selection follows REL_17_12 numeric.c; see the pinned contract in docs/evidence.
The 4096 coefficient-digit work bound exceeds every admitted binary64 tuner expression.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import isfinite, isqrt
import re
from collections.abc import Iterable
from .errors import CodecError

MAX_SCALE = 16383
MAX_COEFFICIENT_BITS = 13606  # fewer than4097 decimal digits; no global int-limit changes
NUMBER = re.compile(r"\A([+-]?)([0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE]([+-]?[0-9]+))?\Z")


def _integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _round_ratio(numerator: int, denominator: int) -> int:
    """Nearest integer, with exact halfway values rounded away from zero."""
    negative = (numerator < 0) != (denominator < 0)
    quotient, remainder = divmod(abs(numerator), abs(denominator))
    quotient += 2 * remainder >= abs(denominator)
    return -quotient if negative else quotient


@dataclass(frozen=True)
class PgNumeric:
    coefficient: int
    scale: int

    def __post_init__(self):
        if (
            not _integer(self.coefficient)
            or not _integer(self.scale)
            or not 0 <= self.scale <= MAX_SCALE
        ):
            raise CodecError(
                "invalid_numeric", "Expected an integer coefficient and valid display scale"
            )
        if self.coefficient.bit_length() > MAX_COEFFICIENT_BITS:
            raise CodecError(
                "numeric_profile_limit", "Coefficient exceeds the source-codec work bound"
            )

    @classmethod
    def from_text(cls, text: str) -> "PgNumeric":
        if not isinstance(text, str) or len(text) > 20000 or not (match := NUMBER.fullmatch(text)):
            raise CodecError("invalid_numeric_text", "Expected a finite decimal literal")
        mantissa = match[2]
        whole, _, fraction = mantissa.partition(".")
        digits = (whole + fraction).lstrip("0") or "0"
        exponent_text = match[3] or "0"
        if len(exponent_text.lstrip("+-")) > 5 or len(digits) > 4096:
            raise CodecError("numeric_profile_limit", "Decimal literal exceeds the bounded codec")
        exponent = int(exponent_text)
        scale = len(fraction) - exponent
        if scale > MAX_SCALE or scale < -4096 or len(digits) + max(0, -scale) > 4096:
            raise CodecError("numeric_profile_limit", "Decimal exponent exceeds the bounded codec")
        coefficient = int(digits)
        if match[1] == "-":
            coefficient = -coefficient
        if scale < 0:
            coefficient *= 10**-scale
            scale = 0
        return cls(coefficient, scale)

    @property
    def text(self) -> str:
        sign = "-" if self.coefficient < 0 else ""
        digits = str(abs(self.coefficient))
        if self.scale == 0:
            return sign + digits
        digits = digits.zfill(self.scale + 1)
        return sign + digits[: -self.scale] + "." + digits[-self.scale :]

    def as_fraction(self) -> Fraction:
        return Fraction(self.coefficient, 10**self.scale)

    def add(self, other: "PgNumeric") -> "PgNumeric":
        scale = max(self.scale, other.scale)
        return PgNumeric(
            self.coefficient * 10 ** (scale - self.scale)
            + other.coefficient * 10 ** (scale - other.scale),
            scale,
        )

    def sub(self, other: "PgNumeric") -> "PgNumeric":
        return self.add(PgNumeric(-other.coefficient, other.scale))

    def mul(self, other: "PgNumeric") -> "PgNumeric":
        return PgNumeric(self.coefficient * other.coefficient, self.scale + other.scale)

    def _weight_first(self) -> tuple[int, int]:
        if self.coefficient == 0:
            return 0, 0
        coefficient = abs(self.coefficient)
        weight = (len(str(coefficient)) - self.scale - 1) // 4
        shift = -self.scale - 4 * weight
        first = coefficient * 10**shift if shift >= 0 else coefficient // 10**-shift
        return weight, first

    def division_scale(self, other: "PgNumeric") -> int:
        weight, first = self._weight_first()
        other_weight, other_first = other._weight_first()
        quotient_weight = weight - other_weight - (first <= other_first)
        return min(1000, max(16 - 4 * quotient_weight, self.scale, other.scale, 0))

    def div(self, other: "PgNumeric") -> "PgNumeric":
        if other.coefficient == 0:
            raise CodecError("division_by_zero", "PostgreSQL numeric division by zero")
        scale = self.division_scale(other)
        shift = scale + other.scale - self.scale
        numerator, denominator = self.coefficient, other.coefficient
        if shift >= 0:
            numerator *= 10**shift
        else:
            denominator *= 10**-shift
        return PgNumeric(_round_ratio(numerator, denominator), scale)

    def round(self, scale: int) -> "PgNumeric":
        if not _integer(scale) or abs(scale) > MAX_SCALE:
            raise CodecError("invalid_scale", "Unsupported decimal rounding scale")
        if scale >= self.scale:
            return PgNumeric(self.coefficient * 10 ** (scale - self.scale), scale)
        coefficient = _round_ratio(self.coefficient, 10 ** (self.scale - scale))
        return (
            PgNumeric(coefficient, scale) if scale >= 0 else PgNumeric(coefficient * 10**-scale, 0)
        )

    def sqrt(self) -> "PgNumeric":
        if self.coefficient < 0:
            raise CodecError(
                "numeric_sqrt_negative", "PostgreSQL cannot take a negative square root"
            )
        weight, _ = self._weight_first()
        scale = min(1000, max(16 - (2 * weight + 1), self.scale, 0))
        shift = 2 * scale - self.scale
        numerator, denominator = self.coefficient, 1
        if shift >= 0:
            numerator *= 10**shift
        else:
            denominator = 10**-shift
        coefficient = isqrt(numerator // denominator)
        if 4 * numerator >= denominator * (2 * coefficient + 1) ** 2:
            coefficient += 1
        return PgNumeric(coefficient, scale)

    def to_float8(self) -> float:
        value = float(self.text)
        if not isfinite(value):
            raise CodecError("float_overflow", "NUMERIC cannot be represented as finite float8")
        if value == 0 and self.coefficient != 0:
            raise CodecError("float_underflow", "Nonzero NUMERIC underflows float8")
        return value


def numeric_sum(values: Iterable[PgNumeric | None]) -> PgNumeric | None:
    result: PgNumeric | None = None
    for value in values:
        if value is not None:
            result = value if result is None else result.add(value)
    return result
