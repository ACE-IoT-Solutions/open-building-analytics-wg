"""Complete Source result data; shared serializer owns evidence, not detectors."""

import pandas as pd

from ..zone_shared.evidence import confirm, hours
from ..zone_shared.result import NativeResult


def empty(rule, equipment, site, building, kind, fingerprint=""):
    return NativeResult(
        dict(
            rule_id=rule,
            equipment_id=equipment,
            site_id=site,
            building_id=building,
            equipment_type=kind,
            status="PASS",
            applicable=False,
            missing_roles=[],
            fault_hours=None,
            fault_pct=None,
            sample_count=0,
            fault_sample_count=0,
            metrics={},
            evidence={},
            notes="",
            params_fingerprint=fingerprint,
        )
    )


def skipped(result, missing, note=""):
    result.body.update(
        status="SKIPPED_MISSING_ROLES",
        missing_roles=missing,
        notes=note or "SKIPPED — missing roles: " + ", ".join(missing),
    )
    return result


def finalize(result, raw, poll, delay, metrics, plots, active=None):
    raw = raw.fillna(False).astype(bool)
    if active is not None:
        active = active.reindex(raw.index).fillna(False).astype(bool)
        raw = raw & active
        applied = True
    else:
        active = pd.Series(True, index=raw.index)
        applied = False
    confirmed = confirm(raw, poll, delay)
    total, count, active_count = len(raw), int(confirmed.sum()), int(active.sum())
    active_hours, fault_hours = hours(active, poll), hours(confirmed, poll)
    percentage = 100.0 * fault_hours / active_hours if active_hours else 0.0
    metrics = dict(metrics)
    metrics.setdefault("active_sample_count", active_count)
    metrics.setdefault("total_sample_count", total)
    result.body.update(
        status="FAULT" if count else "PASS",
        applicable=True,
        fault_hours=round(fault_hours, 2),
        fault_pct=round(percentage, 2),
        sample_count=active_count if applied else total,
        fault_sample_count=count,
        metrics=metrics,
        notes=f"{fault_hours:.1f}h fault ({percentage:.1f}% of active)"
        if count
        else "No confirmed faults",
    )
    result.raw, result.confirmed, result.plots = raw, confirmed, plots
    return result
