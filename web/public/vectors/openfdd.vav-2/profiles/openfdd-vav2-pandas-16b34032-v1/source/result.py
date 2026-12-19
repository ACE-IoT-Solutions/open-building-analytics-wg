"""Actual native result identity and original sixteen-field publisher."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
import pandas as pd
from .clock import confirm, hours_true
from .evidence import json_safe, series_summary, intervals


@dataclass
class TerminalSetbackResult:
    rule_id: str
    equipment_id: str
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

    def to_dict(self):
        evidence = dict(
            gate_source=(self.metrics or {}).get("gate_source"),
            proof_quality=(self.metrics or {}).get("quality_confidence"),
            confirmed_fault=None,
        )
        if self.confirmed_fault is not None:
            evidence["confirmed_fault"] = {
                **series_summary(self.confirmed_fault.astype(float), role="confirmed_fault"),
                "fault_intervals": intervals(self.confirmed_fault),
            }
        return dict(
            rule_id=self.rule_id,
            equipment_id=self.equipment_id,
            site_id=self.site_id,
            building_id=self.building_id,
            equipment_type=self.equipment_type,
            status=self.status,
            applicable=self.applicable,
            missing_roles=list(self.missing_roles),
            fault_hours=self.fault_hours,
            fault_pct=self.fault_pct,
            sample_count=self.sample_count,
            fault_sample_count=self.fault_sample_count,
            metrics=json_safe(self.metrics),
            evidence=evidence,
            notes=self.notes,
            params_fingerprint=self.params_fingerprint,
        )


def skipped(
    equipment_id,
    missing,
    *,
    site_id="",
    building_id="",
    equipment_type="UNKNOWN",
    params_fingerprint="",
    notes="",
):
    return TerminalSetbackResult(
        "VAV-2",
        equipment_id,
        "SKIPPED_MISSING_ROLES",
        False,
        site_id=site_id,
        building_id=building_id,
        equipment_type=equipment_type,
        missing_roles=missing,
        notes=notes or f"SKIPPED — missing roles: {', '.join(missing)}",
        params_fingerprint=params_fingerprint,
    )


def not_applicable(equipment_id, kind, **identity):
    return TerminalSetbackResult(
        "VAV-2",
        equipment_id,
        "NOT_APPLICABLE_EQUIPMENT_TYPE",
        False,
        notes=f"NOT_APPLICABLE — rule not applicable to equipment kind '{kind}'",
        **identity,
    )


def error_result(equipment_id, error, **identity):
    return TerminalSetbackResult(
        "VAV-2",
        equipment_id,
        "ERROR",
        False,
        notes=f"ERROR — {type(error).__name__}: {error}",
        **identity,
    )


def finalize(
    equipment_id,
    raw,
    poll_seconds,
    confirm_seconds,
    *,
    metrics,
    plot_series,
    active_mask=None,
    **identity,
):
    raw = raw.fillna(False).astype(bool)
    active = (
        pd.Series(True, index=raw.index)
        if active_mask is None
        else active_mask.reindex(raw.index).fillna(False).astype(bool)
    )
    if active_mask is not None:
        raw = raw & active
    confirmed = confirm(raw, poll_seconds, confirm_seconds)
    total, active_count, count = len(raw), int(active.sum()), int(confirmed.sum())
    active_hours, fault_hours = (
        hours_true(active, poll_seconds),
        hours_true(confirmed, poll_seconds),
    )
    pct = 100.0 * fault_hours / active_hours if active_hours else 0.0
    metrics = dict(metrics or {})
    metrics.setdefault("active_sample_count", active_count)
    metrics.setdefault("total_sample_count", total)
    return TerminalSetbackResult(
        "VAV-2",
        equipment_id,
        "FAULT" if count else "PASS",
        True,
        fault_hours=round(fault_hours, 2),
        fault_pct=round(pct, 2),
        sample_count=active_count if active_mask is not None else total,
        fault_sample_count=count,
        metrics=metrics,
        raw_fault=raw,
        confirmed_fault=confirmed,
        plot_series=plot_series or {},
        notes=f"{fault_hours:.1f}h fault ({pct:.1f}% of active)"
        if count
        else "No confirmed faults",
        **identity,
    )
