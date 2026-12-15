"""Separate binary64 operations with pinned PG float.h range checks.

PostgreSQL terms are retained in licenses/POSTGRESQL-COPYRIGHT.
"""

import math


class ExecutionRangeError(Exception):
    """Reached source numeric-value-out-of-range, SQLSTATE22003."""


def checked(result: float, left: float, right: float) -> float:
    if math.isinf(result) and not math.isinf(left) and not math.isinf(right):
        raise ExecutionRangeError
    return result


def add(left: float, right: float) -> float:
    return checked(left + right, left, right)


def subtract(left: float, right: float) -> float:
    return checked(left - right, left, right)


def multiply(left: float, right: float) -> float:
    result = checked(left * right, left, right)
    if result == 0.0 and left != 0.0 and right != 0.0:
        raise ExecutionRangeError
    return result
