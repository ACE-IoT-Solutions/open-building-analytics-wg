"""Private complete primary quality assessment, independent of normalization OFF.

Witness16b quality.py110–352. Role order, reason precedence, rounded coverage,
source family quirks and full summary fields are retained; no global finite gate.
"""

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any, cast

import numpy as np
import pandas as pd

from .quality_policy import BOUNDS, COMMAND, POSITION, SENTINELS, STATUS, TEXT_STATUS, family


@dataclass
class RoleQuality:
    role: str
    raw: pd.Series
    normalized: pd.Series
    valid: pd.Series
    reason_codes: pd.Series
    valid_sample_count: int
    invalid_sample_count: int
    valid_coverage: float
    reason_counts: dict[str, int]
    first_valid_timestamp: str | None
    last_valid_timestamp: str | None
    quality_confidence: float

    def summary(self) -> dict[str, Any]:
        result = {
            name: getattr(self, name)
            for name in (
                "role",
                "valid_sample_count",
                "invalid_sample_count",
                "valid_coverage",
                "reason_counts",
                "first_valid_timestamp",
                "last_valid_timestamp",
                "quality_confidence",
            )
        }
        result["reason_counts"] = dict(self.reason_counts)
        return result


@dataclass
class FrameQuality:
    roles: dict[str, RoleQuality] = field(default_factory=dict)
    valid_sample_count: int = 0
    invalid_sample_count: int = 0
    valid_coverage: float = 1.0
    reason_counts: dict[str, int] = field(default_factory=dict)
    first_valid_timestamp: str | None = None
    last_valid_timestamp: str | None = None
    quality_confidence: float = 1.0

    def summary(self) -> dict[str, Any]:
        fields = {
            name: getattr(self, name)
            for name in (
                "valid_sample_count",
                "invalid_sample_count",
                "valid_coverage",
                "reason_counts",
                "first_valid_timestamp",
                "last_valid_timestamp",
                "quality_confidence",
            )
        }
        fields["reason_counts"] = dict(self.reason_counts)
        fields["roles"] = {name: role.summary() for name, role in self.roles.items()}
        return fields


def sentinel_mask(numeric: pd.Series) -> pd.Series:
    result = pd.Series(False, index=numeric.index)
    for marker in SENTINELS:
        result = result | np.isclose(numeric, marker, atol=0.0, rtol=0.0) | numeric.eq(marker)
    return result.fillna(False)


def finish(
    role: str, raw: pd.Series, normalized: pd.Series, valid: pd.Series, reason: pd.Series
) -> RoleQuality:
    flags = valid.fillna(False).astype(bool)
    good, bad = int(flags.sum()), int((~flags).sum())
    coverage = good / max(len(flags), 1)
    counts: dict[str, int] = {}
    for code in cast(pd.Series, reason[reason.ne("")]):
        key = str(code)
        counts[key] = counts.get(key, 0) + 1
    first = last = None
    if good and isinstance(flags.index, pd.DatetimeIndex):
        selected = flags.index[flags]
        first, last = str(selected[0]), str(selected[-1])
    share = counts.get("SENTINEL", 0) / max(len(flags), 1)
    confidence = max(0.0, min(1.0, coverage * (1.0 - 0.5 * share)))
    return RoleQuality(
        role,
        raw,
        normalized,
        flags,
        reason,
        good,
        bad,
        round(float(coverage), 4),
        counts,
        first,
        last,
        round(float(confidence), 4),
    )


def normalize(series: pd.Series, role: str) -> RoleQuality:
    raw = series.copy()
    group = family(role)
    reasons = pd.Series("", index=raw.index, dtype=object)
    valid = pd.Series(True, index=raw.index)
    nulls = raw.isna()
    reasons, valid = reasons.mask(nulls, "NULL"), valid & ~nulls
    numeric = cast(pd.Series, pd.to_numeric(raw, errors="coerce"))
    is_status = group in {"status", "command"} or group in STATUS or group in COMMAND
    if is_status:
        text_ok = raw.map(lambda value: str(value).strip().lower() in TEXT_STATUS)
        boolean = raw.map(lambda value: isinstance(value, (bool, np.bool_)))
        nonnumeric = ~nulls & numeric.isna() & ~boolean & ~text_ok.fillna(False)
    else:
        nonnumeric = ~nulls & numeric.isna()
    reasons, valid = reasons.mask(nonnumeric, "NON_NUMERIC"), valid & ~nonnumeric
    sentinels = sentinel_mask(numeric)
    reasons, valid = reasons.mask(sentinels, "SENTINEL"), valid & ~sentinels
    if is_status:
        if group in COMMAND or str(role).endswith("-cmd"):
            outside = (numeric.lt(0.0) | numeric.gt(100.0)) & ~numeric.between(0.0, 1.0)
            reasons = reasons.mask(outside & valid, "OUT_OF_RANGE")
            valid = valid & ~outside
            normalized = numeric.where(valid, np.nan)
        else:
            normalized = raw.where(valid)
        return finish(role, raw, normalized, valid, reasons)
    if group in BOUNDS:
        low, high = BOUNDS[group]
        if group in POSITION or any(key in group for key in ("valve", "damper_position", "speed")):
            outside = valid & ~(numeric.between(0.0, 1.0) | numeric.between(0.0, 100.0))
            reasons, valid = reasons.mask(outside, "OUT_OF_RANGE"), valid & ~outside
        else:
            outside = numeric.lt(low) | numeric.gt(high)
            if group.endswith(("flow", "power", "current")):
                negative = numeric.lt(0)
                reasons, valid = (
                    reasons.mask(negative & valid, "IMPOSSIBLE_FOR_ROLE"),
                    valid & ~negative,
                )
            reasons = reasons.mask(outside & valid, "OUT_OF_RANGE")
            valid = valid & ~outside
    return finish(role, raw, numeric.where(valid, np.nan), valid, reasons)


def assess(frame: pd.DataFrame, roles: Iterable[str]) -> FrameQuality:
    # Source consults role_units even though declared_unit currently does not
    # change its numeric policy; malformed metadata still has observable errors.
    units = frame.attrs.get("role_units") or {}
    result = FrameQuality()
    any_valid = pd.Series(False, index=frame.index)
    reasons: dict[str, int] = {}
    for role in roles:
        if role not in frame.columns:
            continue
        units.get(role)
        quality = normalize(cast(pd.Series, frame[role]), role)
        result.roles[role] = quality
        any_valid = any_valid | quality.valid
        result.valid_sample_count += quality.valid_sample_count
        result.invalid_sample_count += quality.invalid_sample_count
        for code, count in quality.reason_counts.items():
            reasons[code] = reasons.get(code, 0) + count
    denominator = max(result.valid_sample_count + result.invalid_sample_count, 1)
    result.valid_coverage = round(result.valid_sample_count / denominator, 4)
    result.reason_counts = reasons
    if any_valid.any() and isinstance(frame.index, pd.DatetimeIndex):
        selected = frame.index[any_valid]
        result.first_valid_timestamp, result.last_valid_timestamp = (
            str(selected[0]),
            str(selected[-1]),
        )
    if result.roles:
        result.quality_confidence = round(
            float(min(q.quality_confidence for q in result.roles.values())), 4
        )
    return result
