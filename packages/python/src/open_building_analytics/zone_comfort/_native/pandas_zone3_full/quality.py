"""Zone roles plus proof context; reuse reviewed per-role normalization only."""

from typing import Any

import pandas as pd

from ..zone_shared.quality import PROOF_ROLES, normalize


def assess(frame, required, optional) -> tuple[dict[str, Any], dict[str, Any]]:
    roles = tuple(dict.fromkeys((*required, *optional, *PROOF_ROLES)))
    role_units = frame.attrs.get("role_units") or {}
    records, cleaned, reasons = {}, {}, {}
    valid_total = invalid_total = 0
    any_valid = pd.Series(False, index=frame.index)
    for role in roles:
        if role not in frame.columns:
            continue
        column = frame[role]
        # Source evaluates this informational getter before normalization. Its
        # value is unused, but malformed carriers may raise at this boundary.
        _ = role_units.get(role)
        normalized, valid, record = normalize(column, role)
        cleaned[role], records[role] = normalized, record
        any_valid = any_valid | valid
        valid_total += record["valid_sample_count"]
        invalid_total += record["invalid_sample_count"]
        for reason, count in record["reason_counts"].items():
            reasons[reason] = reasons.get(reason, 0) + count
    first = last = None
    if any_valid.any() and isinstance(frame.index, pd.DatetimeIndex):
        labels = frame.index[any_valid]
        first, last = str(labels[0]), str(labels[-1])
    confidence = (
        round(float(min(r["quality_confidence"] for r in records.values())), 4) if records else 1.0
    )
    summary = dict(
        valid_sample_count=valid_total,
        invalid_sample_count=invalid_total,
        valid_coverage=round(valid_total / max(valid_total + invalid_total, 1), 4),
        reason_counts=reasons,
        first_valid_timestamp=first,
        last_valid_timestamp=last,
        quality_confidence=confidence,
        roles=records,
    )
    return summary, cleaned
