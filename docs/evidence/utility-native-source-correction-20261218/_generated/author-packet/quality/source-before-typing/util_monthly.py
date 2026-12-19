"""Handwritten direct-J UTC-month grouping and duplicate bill predicates."""

from . import arithmetic
from .calendar import utc_month
from .fold import history_energy
from .model import ExecutionWitness, HistoryRow, MonthlyBill, Obligation, Scope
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
    groups = {}
    for row in bas:
        groups.setdefault(utc_month(row.clock), {})[row.token] = row.energy_j
    # Keep each utility row, including repeated period/amount. No bill consolidation.
    totals = {}
    faults = 0
    for bill in utility:
        skip = arithmetic.nonpositive(bill.energy_j)
        if isinstance(skip, Obligation):
            return skip
        if skip:
            continue
        values = groups.get(bill.period, {}) if bill.period is not None else {}
        if values:
            # One demanded reduction per month, reused by every duplicate bill.
            if bill.period not in totals:
                totals[bill.period] = arithmetic.reduce_values(
                    values, witness.monthly_orders[bill.period]
                )
            amount = totals[bill.period]
        else:
            amount = 0.0
        percent = arithmetic.difference(amount, bill.energy_j) / bill.energy_j * 100.0
        decision = arithmetic.strict_greater(percent, threshold_percent)
        if isinstance(decision, Obligation):
            return decision
        faults += int(decision)
    return aggregate("UTIL-MONTHLY", scope, float(faults) * 720.0)
