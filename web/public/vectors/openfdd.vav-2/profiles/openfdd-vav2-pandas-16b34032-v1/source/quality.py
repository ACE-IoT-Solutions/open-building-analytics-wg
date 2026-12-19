"""Handwritten role-aware native quality, retaining reached Source spelling quirks."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
import numpy as np
import pandas as pd
from .quality_data import BOUNDS, STATUSES, COMMANDS, POSITIONS, STATUS_WORDS, SENTINELS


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

    def summary(self):
        return dict(
            role=self.role,
            valid_sample_count=self.valid_sample_count,
            invalid_sample_count=self.invalid_sample_count,
            valid_coverage=self.valid_coverage,
            reason_counts=dict(self.reason_counts),
            first_valid_timestamp=self.first_valid_timestamp,
            last_valid_timestamp=self.last_valid_timestamp,
            quality_confidence=self.quality_confidence,
        )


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

    def summary(self):
        return dict(
            valid_sample_count=self.valid_sample_count,
            invalid_sample_count=self.invalid_sample_count,
            valid_coverage=self.valid_coverage,
            reason_counts=dict(self.reason_counts),
            first_valid_timestamp=self.first_valid_timestamp,
            last_valid_timestamp=self.last_valid_timestamp,
            quality_confidence=self.quality_confidence,
            roles={key: value.summary() for key, value in self.roles.items()},
        )


def family(role):
    spelling = role.replace("_", "-").lower()
    if spelling in BOUNDS:
        return spelling
    for key in BOUNDS:
        if key in spelling:
            return key
    if spelling.endswith("-status") or spelling in STATUSES:
        return "status"
    if spelling.endswith("-cmd") or spelling in COMMANDS:
        return "command"
    return spelling


def sentinel_mask(values, sentinels):
    matched: Any = pd.Series(False, index=values.index)
    for value in sentinels:
        matched = matched | np.isclose(values, value, atol=0.0, rtol=0.0) | (values == value)
    return matched.fillna(False)


def finish(role, raw, normalized, valid, reasons):
    valid = valid.fillna(False).astype(bool)
    count, invalid = int(valid.sum()), int((~valid).sum())
    coverage = count / max(len(valid), 1)
    counts = {}
    for code in reasons[reasons != ""]:
        counts[str(code)] = counts.get(str(code), 0) + 1
    first = last = None
    if count and isinstance(valid.index, pd.DatetimeIndex):
        index = valid.index[valid]
        first, last = str(index[0]), str(index[-1])
    share = counts.get("SENTINEL", 0) / max(len(valid), 1)
    confidence = max(0.0, min(1.0, coverage * (1.0 - 0.5 * share)))
    return RoleQuality(
        role,
        raw,
        normalized,
        valid,
        reasons,
        count,
        invalid,
        round(float(coverage), 4),
        counts,
        first,
        last,
        round(float(confidence), 4),
    )


def normalize_role_series(
    series: pd.Series, role, *, sentinels=SENTINELS, bounds=None, declared_unit=None
):
    raw = series.copy()
    kind = family(role)
    reasons = pd.Series("", index=raw.index, dtype=object)
    valid = pd.Series(True, index=raw.index)
    nulls = raw.isna()
    reasons = reasons.mask(nulls, "NULL")
    valid = valid & ~nulls
    numeric: pd.Series = pd.to_numeric(raw, errors="coerce")
    status = kind in {"status", "command"} or kind in STATUSES or kind in COMMANDS
    if status:
        words = raw.map(lambda value: str(value).strip().lower() in STATUS_WORDS)
        bad = (
            (~nulls)
            & numeric.isna()
            & ~raw.map(lambda value: isinstance(value, (bool, np.bool_)))
            & ~words.fillna(False)
        )
    else:
        bad = (~nulls) & numeric.isna()
    reasons = reasons.mask(bad, "NON_NUMERIC")
    valid = valid & ~bad
    sent = sentinel_mask(numeric, sentinels)
    reasons = reasons.mask(sent, "SENTINEL")
    valid = valid & ~sent
    if status:
        if kind in COMMANDS or str(role).endswith("-cmd"):
            low, high = (0.0, 100.0) if bounds is None else bounds
            outside = pd.Series(False, index=raw.index)
            if low is not None:
                outside = outside | (numeric < low)
            if high is not None:
                outside = outside | (numeric > high)
            outside = outside & ~numeric.between(0.0, 1.0)
            reasons = reasons.mask(outside & valid, "OUT_OF_RANGE")
            valid = valid & ~outside
            normalized = numeric.where(valid, np.nan)
        else:
            normalized = raw.where(valid)
        return finish(role, raw, normalized, valid, reasons)
    limits = BOUNDS.get(kind) if bounds is None else bounds
    if limits is not None:
        low, high = limits
        if kind in POSITIONS or any(word in kind for word in ("valve", "damper_position", "speed")):
            bad = valid & ~(numeric.between(0.0, 1.0) | numeric.between(0.0, 100.0))
            reasons = reasons.mask(bad, "OUT_OF_RANGE")
            valid = valid & ~bad
        else:
            outside = pd.Series(False, index=raw.index)
            if low is not None:
                outside = outside | (numeric < low)
            if high is not None:
                outside = outside | (numeric > high)
            if kind.endswith(("flow", "power", "current")):
                negative = numeric < 0
                reasons = reasons.mask(negative & valid, "IMPOSSIBLE_FOR_ROLE")
                valid = valid & ~negative
            reasons = reasons.mask(outside & valid, "OUT_OF_RANGE")
            valid = valid & ~outside
    return finish(role, raw, numeric.where(valid, np.nan), valid, reasons)


def assess_frame(frame, roles=None, *, sentinels=SENTINELS):
    columns = (
        list(roles)
        if roles is not None
        else [column for column in frame.columns if column != "timestamp_utc"]
    )
    sentinels = tuple(sentinels)
    units = frame.attrs.get("role_units") or {}
    quality = FrameQuality()
    any_valid = pd.Series(False, index=frame.index)
    valid = invalid = 0
    counts = {}
    for role in columns:
        if role not in frame.columns:
            continue
        result = normalize_role_series(
            frame[role], role, sentinels=sentinels, declared_unit=units.get(role)
        )
        quality.roles[role] = result
        any_valid = any_valid | result.valid
        valid += result.valid_sample_count
        invalid += result.invalid_sample_count
        for key, value in result.reason_counts.items():
            counts[key] = counts.get(key, 0) + value
    quality.valid_sample_count, quality.invalid_sample_count = valid, invalid
    quality.valid_coverage = round(valid / max(valid + invalid, 1), 4)
    quality.reason_counts = counts
    if any_valid.any() and isinstance(frame.index, pd.DatetimeIndex):
        index = frame.index[any_valid]
        quality.first_valid_timestamp, quality.last_valid_timestamp = str(index[0]), str(index[-1])
    if quality.roles:
        quality.quality_confidence = round(
            float(min(role.quality_confidence for role in quality.roles.values())), 4
        )
    return quality


def apply_normalized(frame, quality, *, attach_raw_and_flags=True):
    columns = {}
    for role, result in quality.roles.items():
        columns[role] = result.normalized
        if attach_raw_and_flags:
            if f"raw:{role}" not in frame.columns:
                columns[f"raw:{role}"] = result.raw
            columns[f"quality:{role}"] = result.valid.astype("int8")
    return frame.assign(**columns) if columns else frame
