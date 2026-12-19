"""Inspectable native f64 alternative; not an adopted public arithmetic owner."""

import math
from collections.abc import Hashable, Mapping
from typing import TypeVar
from .model import Obligation

K = TypeVar("K", bound=Hashable)

OWNER = "UNADOPTED-ordered-binary64-add-divide-v1"


def add(left: float, right: float) -> float:
    return left + right


def difference(left: float, right: float) -> float:
    return abs(left - right)


def held_energy(power_w: float, seconds) -> float:
    # Direct SI, no kWh/kW scaling; normalization/rounding owner must be reviewed.
    return power_w * float(seconds)


def strict_greater(left: float, right: float) -> bool | Obligation:
    if math.isnan(left) or math.isnan(right):
        return Obligation("nonfinite-comparison", "No adopted NaN comparison/diagnostic policy")
    return left > right


def nonpositive(value: float) -> bool | Obligation:
    if math.isnan(value):
        return Obligation("nonfinite-comparison", "No adopted NaN bill comparison policy")
    return value <= 0.0


def reduce_values(values: Mapping[K, float], order: tuple[K, ...], *, mean=False):
    # An internal witness, not dictionary iteration, decides the inspected order.
    assert len(order) == len(values) and set(order) == set(values)
    if not order:
        return None
    iterator = iter(order)
    total = values[next(iterator)]
    for token in iterator:
        total = add(total, values[token])
    return total / len(values) if mean else total
