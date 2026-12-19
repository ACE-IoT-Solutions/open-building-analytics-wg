"""Handwritten direct-J UTC-month grouping and duplicate bill predicates."""

from typing import cast

from . import arithmetic
from .clock_core import utc_month
from .fold import history_energy
from .model import ExecutionWitness, HistoryRow, MonthlyBill, Obligation, Scope, Month, Token
from .model import OpaquePeriod
from .output import aggregate


def evaluate(
    history: tuple[HistoryRow, ...],
    bills: tuple[MonthlyBill, ...],
    threshold_percent: float,
    scope: Scope,
    witness: ExecutionWitness,
):
    assert witness.arithmetic_owner == arithmetic.OWNER
    assert len({row.token for row in bills}) == len(bills)
    utility = tuple(row for row in bills if row.energy_j is not None)
    if not utility:
        return aggregate("UTIL-MONTHLY", scope, None)
    bas = history_energy(history, witness)
    if isinstance(bas, Obligation):
        return bas
    groups: dict[Month | None, dict[Token, float]] = {}
    for row in bas:
        groups.setdefault(utc_month(row.clock), {})[row.token] = row.energy_j
    # Keep each utility row, including repeated period/amount. No bill consolidation.
    totals = {}
    faults = 0
    for bill in utility:
        energy = cast(float, bill.energy_j)
        skip = arithmetic.nonpositive(energy)
        if isinstance(skip, Obligation):
            return skip
        if skip:
            continue
        period = bill.period
        if isinstance(period, OpaquePeriod):
            return Obligation(
                "monthly-period-codec", "Bind opaque monthly period before group lookup"
            )
        values = groups.get(period, {}) if period is not None else {}
        if values:
            # One demanded reduction per month, reused by every duplicate bill.
            if period not in totals:
                totals[period] = arithmetic.reduce_values(
                    values, witness.monthly_orders[cast(tuple[int, int], period)]
                )
            amount = totals[period]
        else:
            amount = 0.0
        percent = arithmetic.difference(cast(float, amount), energy) / energy * 100.0
        decision = arithmetic.strict_greater(percent, threshold_percent)
        if isinstance(decision, Obligation):
            return decision
        faults += int(decision)
    return aggregate("UTIL-MONTHLY", scope, float(faults) * 720.0)
