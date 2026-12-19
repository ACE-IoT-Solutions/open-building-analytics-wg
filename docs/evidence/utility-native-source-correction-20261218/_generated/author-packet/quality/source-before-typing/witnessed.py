"""Internal witnessed native pipeline, not a public API or adopted ordering rule."""

from .model import ExecutionWitness, HistoryRow, IntervalBill, MonthlyBill, Scope
from .util_interval import evaluate as interval
from .util_monthly import evaluate as monthly


def interval_execution(
    scope: Scope,
    history: tuple[HistoryRow, ...],
    bills: tuple[IntervalBill, ...],
    threshold_j: float,
    witness: ExecutionWitness,
):
    return interval(history, bills, threshold_j, scope, witness)


def monthly_execution(
    scope: Scope,
    history: tuple[HistoryRow, ...],
    bills: tuple[MonthlyBill, ...],
    threshold_percent: float,
    witness: ExecutionWitness,
):
    return monthly(history, bills, threshold_percent, scope, witness)
