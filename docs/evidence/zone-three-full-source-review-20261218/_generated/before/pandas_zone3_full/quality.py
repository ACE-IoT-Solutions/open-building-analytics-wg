"""Zone roles plus proof context; reuse reviewed per-role normalization only."""

import pandas as pd

from zone_shared.quality import PROOF_ROLES, normalize


def assess(frame, required, optional):
    roles = tuple(dict.fromkeys((*required, *optional, *PROOF_ROLES)))
    records, cleaned, reasons = {}, {}, {}
    valid_total = invalid_total = 0
    any_valid = pd.Series(False, index=frame.index)
    for role in roles:
        if role not in frame.columns:
            continue
        normalized, valid, record = normalize(frame[role], role)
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
    return summary, frame.assign(**cleaned) if cleaned else frame
