"""Private primary result ownership and confirmation summary stage.

Source witness16b base.py99–119,311–368; complete field layout retained. The fixed
adapter's full-precision tuple hours are deliberately separate from display fields.
"""

from dataclasses import dataclass, field
from typing import Any, TypedDict

import pandas as pd

from .time import confirm, hours


class Context(TypedDict):
    site_id: str
    building_id: str
    equipment_type: str


@dataclass
class RuleResult:
    rule_id: str
    equipment_id: Any
    status: str
    applicable: bool
    site_id: str = ""
    building_id: str = ""
    equipment_type: str = "UNKNOWN"
    missing_roles: list[str] = field(default_factory=list)
    fault_hours: float | None = None
    fault_pct: float | None = None
    sample_count: int = 0
    fault_sample_count: int = 0
    metrics: dict[str, Any] = field(default_factory=dict)
    debug: pd.DataFrame | None = None
    notes: str = ""
    raw_fault: pd.Series | None = None
    confirmed_fault: pd.Series | None = None
    plot_series: dict[str, pd.Series] = field(default_factory=dict)
    params_fingerprint: str = ""


def finalize(
    rule: str,
    equipment: Any,
    raw: pd.Series,
    poll_seconds: float,
    confirm_seconds: float,
    *,
    context: Context,
    metrics: dict[str, Any],
    plot_series: dict[str, pd.Series],
    active_mask: pd.Series | None,
    pct_mask: pd.Series | None,
    fingerprint: str,
) -> RuleResult:
    flags = raw.fillna(False).astype(bool)
    if active_mask is None:
        active = pd.Series(True, index=flags.index)
    else:
        active = active_mask.reindex(flags.index).fillna(False).astype(bool)
        flags = flags & active
    confirmed = confirm(flags, poll_seconds, confirm_seconds)
    active_rows, fault_rows = int(active.sum()), int(confirmed.sum())
    active_hours, fault_hours = hours(active, poll_seconds), hours(confirmed, poll_seconds)
    if pct_mask is not None:
        assessed = pct_mask.reindex(flags.index).fillna(False).astype(bool)
        denominator = hours(assessed, poll_seconds)
    else:
        denominator = active_hours
    percentage = 100.0 * fault_hours / denominator if denominator else 0.0
    output_metrics = dict(metrics)
    if pct_mask is not None:
        output_metrics["active_hours"] = round(denominator, 6)
    output_metrics.setdefault("active_sample_count", active_rows)
    output_metrics.setdefault("total_sample_count", len(flags))
    return RuleResult(
        rule_id=rule,
        equipment_id=equipment,
        status="FAULT" if fault_rows > 0 else "PASS",
        applicable=True,
        **context,
        fault_hours=round(fault_hours, 2),
        fault_pct=round(percentage, 2),
        sample_count=active_rows if active_mask is not None else len(flags),
        fault_sample_count=fault_rows,
        metrics=output_metrics,
        raw_fault=flags,
        confirmed_fault=confirmed,
        plot_series=plot_series or {},
        notes=(
            f"{fault_hours:.1f}h fault ({percentage:.1f}% of active)"
            if fault_rows
            else "No confirmed faults"
        ),
        params_fingerprint=fingerprint,
    )


def adapter_tuple(result: RuleResult, poll_seconds: float) -> tuple[float | None, str, RuleResult]:
    if result.status == "PASS":
        return 0.0, "PASS", result
    if result.confirmed_fault is not None and result.status == "FAULT":
        return hours(result.confirmed_fault, poll_seconds), "FAULT", result
    return result.fault_hours, str(result.status), result
