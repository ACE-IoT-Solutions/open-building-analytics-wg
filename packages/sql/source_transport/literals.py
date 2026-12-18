"""Pinned renderer spelling of fetched native parameter doubles; no arithmetic substitution."""

import math


def render(value):
    if type(value) is not float or not math.isfinite(value):
        raise ValueError("Renderer requires a fetched finite native DOUBLE")
    # This intentionally prints negativezero as0, matching original int-looking literals.
    return str(int(value)) if value.is_integer() else repr(value)


def coefficient_scale(literal):
    """Lexical coefficient/scale of an owned rendered literal, not caller-supplied SQL."""
    if type(literal) is not str:
        raise ValueError("Expected owned literal text")
    sign = -1 if literal.startswith("-") else 1
    unsigned = literal.removeprefix("-")
    mantissa, marker, exponent = unsigned.partition("e")
    whole, decimal, fraction = mantissa.partition(".")
    if not whole or any(v not in "0123456789" for v in whole + fraction):
        raise ValueError("Invalid owned decimal literal")
    if decimal and not fraction:
        raise ValueError("Empty owned decimal fraction")
    if marker:
        digits = exponent.removeprefix("-").removeprefix("+")
        if not digits or any(v not in "0123456789" for v in digits):
            raise ValueError("Invalid owned decimal exponent")
    scale = len(fraction) - int(exponent if marker else "0")
    coefficient = (whole + fraction).lstrip("0") or "0"
    if scale < 0:
        coefficient += "0" * -scale
        scale = 0
    return sign, coefficient, scale
