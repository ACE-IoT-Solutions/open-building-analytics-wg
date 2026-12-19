"""Handwritten direct-J exact-instant relation/join/MAE pipeline."""

from typing import cast

from . import arithmetic
from .clock_core import same_instant
from .fold import history_energy
from .model import ExecutionWitness, HistoryRow, IntervalBill, Obligation, Scope
from .output import aggregate


def evaluate(
    history: tuple[HistoryRow, ...],
    bills: tuple[IntervalBill, ...],
    threshold_j: float,
    scope: Scope,
    witness: ExecutionWitness,
):
    assert witness.arithmetic_owner == arithmetic.OWNER
    assert len({row.token for row in bills}) == len(bills)
    utility = tuple(row for row in bills if row.energy_j is not None)
    if not utility:
        return aggregate("UTIL-INTERVAL", scope, 0.0)
    bas = history_energy(history, witness)
    if isinstance(bas, Obligation):
        return bas
    # Complete Cartesian join: no dict key collapse, dedup or nearest timestamp.
    errors = {
        (left.token, right.token): arithmetic.difference(left.energy_j, cast(float, right.energy_j))
        for left in bas
        for right in utility
        if same_instant(left.clock, right.clock)
    }
    if not errors:
        return aggregate("UTIL-INTERVAL", scope, 0.0)
    mean = arithmetic.reduce_values(errors, witness.interval_order, mean=True)
    decision = arithmetic.strict_greater(cast(float, mean), threshold_j)
    if isinstance(decision, Obligation):
        return decision
    return aggregate("UTIL-INTERVAL", scope, 720.0 if decision else 0.0)
