"""Source-coordinate binary64 operations, each checked before its result is reused."""

import math

from ._binding import finite


class ArithmeticUnavailable(ValueError):
    pass


def checked(value: float) -> float:
    if not math.isfinite(value):
        raise ArithmeticUnavailable()
    return value


def add(left: float, right: float) -> float:
    return checked(left + right)


def subtract(left: float, right: float) -> float:
    return checked(left - right)


def multiply(left: float, right: float) -> float:
    return checked(left * right)


def divide(left: float, right: float) -> float:
    if right == 0.0:
        raise ArithmeticUnavailable()
    return checked(left / right)


def mean(values) -> float:
    total = 0.0
    count = 0
    for value in values:
        total = add(total, value)
        count += 1
    return divide(total, float(count))


def forward(value: float, unit: str) -> float:
    if unit == "°F":
        return add(multiply(value, 1.8), 32.0)
    if unit == "°F difference":
        return multiply(value, 1.8)
    if unit == "inH2O":
        return divide(value, 249.08891)
    if unit == "psi":
        return divide(value, 6894.757293168)
    return value


def inverse(value: float, unit: str) -> float:
    if unit == "°F":
        return divide(subtract(value, 32.0), 1.8)
    if unit == "°F difference":
        return divide(value, 1.8)
    if unit == "inH2O":
        return multiply(value, 249.08891)
    if unit == "psi":
        return multiply(value, 6894.757293168)
    return value


def cell(value: object, unit: str) -> float | None:
    if not finite(value):
        return None
    number = float(value)
    if unit == "%" and not 0.0 <= number <= 100.0:
        return None
    if unit == "1" and number not in (0.0, 1.0):
        return None
    return number


def available(value: float, unit: str) -> dict:
    return {"state": "available", "value": value, "wireHex": value.hex(), "unit": unit}


def unavailable(unit: str, reason: str, *, skipped: bool = False) -> dict:
    return {"state": "not_evaluated" if skipped else "unavailable", "reason": reason, "unit": unit}


def component(
    name: str, truth: bool | None, reason: str | None = None, *, skipped: bool = False
) -> dict:
    state = (
        ("known_true" if truth else "known_false")
        if truth is not None
        else ("not_evaluated" if skipped else "unavailable")
    )
    return {"id": name, "state": state, "reason": None if truth is not None else reason}
