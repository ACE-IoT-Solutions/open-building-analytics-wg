"""Handwritten scaled-integer arithmetic from PostgreSQL numeric.c and fixed ABI.

PostgreSQL terms are retained in licenses/POSTGRESQL-COPYRIGHT.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Numeric:
    coefficient: int
    scale: int

    @classmethod
    def literal(cls, text: str) -> Numeric:
        # SQL source renderer uses fixed or scientific Python float representations.
        mantissa, _, exponent = text.lower().partition("e")
        whole, dot, fraction = mantissa.partition(".")
        coefficient = int(whole + fraction)
        scale = (len(fraction) if dot else 0) - int(exponent or "0")
        if scale < 0:
            return cls(coefficient * 10**-scale, 0)
        return cls(coefficient, scale)

    def add(self, other: Numeric) -> Numeric:
        scale = max(self.scale, other.scale)
        return Numeric(
            self.coefficient * 10 ** (scale - self.scale)
            + other.coefficient * 10 ** (scale - other.scale),
            scale,
        )

    def multiply(self, other: Numeric) -> Numeric:
        return Numeric(self.coefficient * other.coefficient, self.scale + other.scale)

    def leading(self) -> tuple[int, int]:
        value = abs(self.coefficient)
        if not value:
            return 0, 0
        weight = (len(str(value)) - self.scale - 1) // 4
        shift = self.scale + weight * 4
        first = value // 10**shift if shift >= 0 else value * 10**-shift
        return weight, first

    def divide(self, other: Numeric) -> Numeric:
        if other.coefficient == 0:
            raise ZeroDivisionError
        wn, fn = self.leading()
        wd, fd = other.leading()
        qweight = wn - wd - int(fn <= fd)
        scale = min(1000, max(16 - 4 * qweight, self.scale, other.scale, 0))
        numerator = abs(self.coefficient) * 10 ** (other.scale + scale)
        denominator = abs(other.coefficient) * 10**self.scale
        quotient, remainder = divmod(numerator, denominator)
        if remainder * 2 >= denominator:
            quotient += 1
        if (self.coefficient < 0) != (other.coefficient < 0):
            quotient = -quotient
        return Numeric(quotient, scale)

    def text(self) -> str:
        sign = "-" if self.coefficient < 0 else ""
        digits = str(abs(self.coefficient)).zfill(self.scale + 1)
        if self.scale:
            return sign + digits[: -self.scale] + "." + digits[-self.scale :]
        return sign + digits


ZERO = Numeric(0, 1)
HOUR = Numeric(36000, 1)
PERCENT = Numeric(1000, 1)


def divide_decimal(left, right):
    """Bridge exact fixed-scale elapsed arithmetic to PG numeric division."""
    from decimal import Decimal

    return Decimal(Numeric.literal(str(left)).divide(Numeric.literal(str(right))).text())
