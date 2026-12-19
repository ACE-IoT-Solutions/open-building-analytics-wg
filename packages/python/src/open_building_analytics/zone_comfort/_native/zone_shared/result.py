"""Owned result record; complete source body and actual array clocks stay distinct."""

from .text import source_text
from .typing_helpers import numeric, series
from dataclasses import dataclass, field
import numpy as np
import pandas as pd
from . import evidence
from .indexed import index_record
from .limits import type_name


@dataclass
class NativeResult:
    body: dict
    raw: pd.Series | None = None
    confirmed: pd.Series | None = None
    plots: dict = field(default_factory=dict)

    def wire(self, caller_index: dict) -> dict:
        body = dict(self.body)
        metrics = body["metrics"]
        summary = None
        if self.confirmed is not None:
            summary = evidence.summary(self.confirmed.astype(float), "confirmed_fault")
            summary["fault_intervals"] = evidence.intervals(self.confirmed)
        body["evidence"] = dict(
            gate_source=metrics.get("gate_source"),
            proof_quality=metrics.get("quality_confidence"),
            confirmed_fault=summary,
        )
        body["metrics"] = evidence.safe(metrics)

        def mask(series):
            if series is None:
                return None
            result = []
            for value in series.tolist():
                if value is None or value is pd.NA or value is pd.NaT:
                    result.append(None)
                elif isinstance(value, (bool, np.bool_)):
                    result.append(bool(value))
                elif isinstance(value, (float, np.floating)) and np.isnan(value):
                    result.append(None)
                else:
                    raise TypeError("Non-Boolean native mask")
            return result

        return dict(
            result=body,
            index=caller_index,
            raw=mask(self.raw),
            confirmed=mask(self.confirmed),
            plotSeries={
                key: [evidence.safe(value) for value in series.tolist()]
                for key, series in self.plots.items()
            },
            debug=None,
            seriesIndices=dict(
                raw=index_record(self.raw.index, pd, np) if self.raw is not None else None,
                confirmed=index_record(self.confirmed.index, pd, np)
                if self.confirmed is not None
                else None,
                plots={key: index_record(value.index, pd, np) for key, value in self.plots.items()},
                debug=None,
            ),
        )


def empty(rule: str, spec: dict, equipment_type: str, fingerprint: str = "") -> NativeResult:
    return NativeResult(
        dict(
            rule_id=rule,
            equipment_id=spec["equipmentId"],
            site_id=spec["siteId"] or source_text(spec["attributes"].get("site_id", "")),
            building_id=spec["buildingId"]
            or source_text(spec["attributes"].get("building_id", "")),
            equipment_type=equipment_type,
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


def per_role(frame: pd.DataFrame, role: str, mask: pd.Series, statistics: dict) -> dict:
    flags = mask.fillna(False).astype(bool)
    count = int(flags.sum())
    first = last = None
    if count and isinstance(flags.index, pd.DatetimeIndex):
        labels = flags.index[flags]
        first, last = (str(labels[0]), str(labels[-1]))
    record = dict(
        role=role,
        sensor_type=type_name(role),
        fault_samples=count,
        fault_hours=round(evidence.hours(flags, 0), 3) if count else 0.0,
        silence_hours=statistics["silence_hours"],
        first_fault_timestamp=first,
        last_fault_timestamp=last,
        faulted=count > 0,
    )
    if role in frame.columns and count:
        values = series(numeric(frame[role])[flags])
        if values.notna().any():
            record.update(
                fault_mean=round(float(values.mean()), 3),
                fault_min=round(float(values.min()), 3),
                fault_max=round(float(values.max()), 3),
            )
    record.update(statistics)
    identities = frame.attrs.get("series_ids")
    identity = identities.get(role) if isinstance(identities, dict) else None
    if identity:
        record["series_id"] = source_text(identity)
    return record
