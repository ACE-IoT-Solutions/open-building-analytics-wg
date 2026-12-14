"""Finite source float8 operations; errors never become healthy/unknown verdicts."""

from math import isfinite
from ._codec import CodecError


def result(value: float) -> float:
    if not isfinite(value):
        raise CodecError("float_overflow", "Source float8 arithmetic is unrepresentable")
    return value


def add(a: float, b: float) -> float:
    return result(a + b)


def sub(a: float, b: float) -> float:
    return result(a - b)


def mul(a: float, b: float) -> float:
    value = result(a * b)
    if value == 0 and a != 0 and b != 0:
        raise CodecError("float_underflow", "Nonzero source float8 product underflows")
    return value


def div(a: float, b: float) -> float:
    if b == 0:
        raise CodecError("division_by_zero", "Source float8 division by zero")
    value = result(a / b)
    if value == 0 and a != 0:
        raise CodecError("float_underflow", "Nonzero source float8 quotient underflows")
    return value
