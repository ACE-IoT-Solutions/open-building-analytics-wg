"""Native proof-column quality context. Swept sensor values are restored later."""

from .text import source_text
from .typing_helpers import numeric, column
import json
from typing import Any
import numpy as np
import pandas as pd
from .limits import DATA

LITERALS = json.loads((DATA / "context-literals.json").read_text())
BOUNDS = LITERALS["ROLE_BOUNDS"]
STATUS = set(LITERALS["STATUS_ROLES"])
COMMAND = set(LITERALS["COMMAND_ROLES"])
POSITION = set(LITERALS["POSITION_ROLES"])
PROOF_ROLES = tuple(
    dict.fromkeys(
        (
            role
            for key in [
                "FAN_PROOF_ROLES",
                "FAN_CMD_FALLBACK",
                "PUMP_PROOF_ROLES",
                "PUMP_CMD_FALLBACK",
                "COMPRESSOR_ROLES",
            ]
            for role in LITERALS[key]
        )
    )
)


def family(role: str) -> str:
    name = role.replace("_", "-").lower()
    if name in BOUNDS:
        return name
    for key in BOUNDS:
        if key in name:
            return key
    if name.endswith("-status") or name in STATUS:
        return "status"
    if name.endswith("-cmd") or name in COMMAND:
        return "command"
    return name


def normalize(series: pd.Series, role: str):
    raw = series.copy()
    kind = family(role)
    reason = pd.Series("", index=raw.index, dtype=object)
    null = raw.isna()
    valid = ~null
    reason = reason.mask(null, "NULL")
    numbers = numeric(raw)
    categorical = kind in {"status", "command"} or kind in STATUS or kind in COMMAND
    if categorical:
        accepted = raw.map(
            lambda value: source_text(value).strip().lower()
            in {
                "occupancy_status",
                "unoccupied",
                "occ",
                "unocc",
                "true",
                "false",
                "on",
                "off",
                "yes",
                "no",
            }
        )
        nonnumeric = (
            ~null
            & numbers.isna()
            & ~raw.map(lambda value: isinstance(value, (bool, np.bool_)))
            & ~accepted.fillna(False)
        )
    else:
        nonnumeric = ~null & numbers.isna()
    reason = reason.mask(nonnumeric, "NON_NUMERIC")
    valid &= ~nonnumeric
    sentinel = pd.Series(False, index=raw.index)
    for number in LITERALS["DEFAULT_SENTINELS"]:
        sentinel |= np.isclose(numbers, number, atol=0.0, rtol=0.0) | (numbers == number)
    sentinel = sentinel.fillna(False)
    reason = reason.mask(sentinel, "SENTINEL")
    valid &= ~sentinel
    command = kind in COMMAND or role.endswith("-cmd")
    bound = (0.0, 100.0) if categorical and command else None if categorical else BOUNDS.get(kind)
    if bound is not None:
        low, high = bound
        outside = pd.Series(False, index=raw.index)
        if low is not None:
            outside |= numbers < low
        if high is not None:
            outside |= numbers > high
        if categorical:
            outside &= ~numbers.between(0.0, 1.0)
        elif kind in POSITION or any(
            (token in kind for token in ("valve", "damper_position", "speed"))
        ):
            outside = ~(numbers.between(0.0, 1.0) | numbers.between(0.0, 100.0))
        elif kind.endswith(("flow", "power", "current")):
            negative = numbers < 0
            reason = reason.mask(negative & valid, "IMPOSSIBLE_FOR_ROLE")
            valid &= ~negative
        reason = reason.mask(outside & valid, "OUT_OF_RANGE")
        valid &= ~outside
    normalized = raw.where(valid) if categorical and (not command) else numbers.where(valid, np.nan)
    valid = valid.fillna(False).astype(bool)
    count = int(valid.sum())
    n = max(len(valid), 1)
    counts = {}
    for code in reason[reason != ""]:
        counts[str(code)] = counts.get(str(code), 0) + 1
    first = last = None
    if count and isinstance(valid.index, pd.DatetimeIndex):
        labels = valid.index[valid]
        first, last = (str(labels[0]), str(labels[-1]))
    sentinel_share = counts.get("SENTINEL", 0) / n
    confidence = max(0.0, min(1.0, count / n * (1.0 - 0.5 * sentinel_share)))
    record: dict[str, Any] = dict(
        role=role,
        valid_sample_count=count,
        invalid_sample_count=int((~valid).sum()),
        valid_coverage=round(float(count / n), 4),
        reason_counts=counts,
        first_valid_timestamp=first,
        last_valid_timestamp=last,
        quality_confidence=round(float(confidence), 4),
    )
    return (normalized, valid, record)


def assess(frame: pd.DataFrame):
    cleaned = {}
    roles: dict[str, dict[str, Any]] = {}
    counts = {}
    valid_total = invalid_total = 0
    any_valid = pd.Series(False, index=frame.index)
    for role in PROOF_ROLES:
        if role not in frame.columns:
            continue
        normalized, valid, record = normalize(column(frame, role), role)
        cleaned[role] = normalized
        roles[role] = record
        any_valid |= valid
        valid_total += record["valid_sample_count"]
        invalid_total += record["invalid_sample_count"]
        for code, count in record["reason_counts"].items():
            counts[code] = counts.get(code, 0) + count
    first = last = None
    if any_valid.any() and isinstance(frame.index, pd.DatetimeIndex):
        labels = frame.index[any_valid]
        first, last = (str(labels[0]), str(labels[-1]))
    summary = dict(
        valid_sample_count=valid_total,
        invalid_sample_count=invalid_total,
        valid_coverage=round(valid_total / max(valid_total + invalid_total, 1), 4),
        reason_counts=counts,
        first_valid_timestamp=first,
        last_valid_timestamp=last,
        quality_confidence=round(float(min((r["quality_confidence"] for r in roles.values()))), 4)
        if roles
        else 1.0,
        roles=roles,
    )
    return (summary, frame.assign(**cleaned) if cleaned else frame)
