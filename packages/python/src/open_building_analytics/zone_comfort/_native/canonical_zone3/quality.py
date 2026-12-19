"""Direct canonical quantity bounds over semantic finite/unknown observations."""

from typing import Any

import numpy as np
import pandas as pd
from ..zone_shared.quality import PROOF_ROLES, family, STATUS, COMMAND
from ..zone_shared.text import source_text
from .role_policy import lookup

# Literal canonical unit bounds. No guessed conversion for ungrounded legacy
# power/flow names: their explicit binding supplies unit-aware bounds instead.
BOUNDS = {
    "zone_air_temperature": (4.444444, 37.777778),
    "zone-temp": (4.444444, 37.777778),
    "discharge_air_temperature": (1.666667, 60.0),
    "supply-air-temp": (1.666667, 60.0),
    "mixed_air_temperature": (-6.666667, 54.444444),
    "return_air_temperature": (4.444444, 43.333333),
    "outdoor_air_intake_temperature": (-40.0, 54.444444),
    "supply_chilled_water_temperature": (0.0, 26.666667),
    "return_chilled_water_temperature": (0.0, 32.222222),
    "supply_hot_water_temperature": (15.555556, 104.444444),
    "return_hot_water_temperature": (10.0, 98.888889),
    "discharge_air_volume_flow_rate": (0.0, 9.43894),
    "discharge_air_static_pressure": (-497.68, 1493.04),
    "chilled_water_pressure_delta": (0.0, 344737.85),
    "chilled_water_volume_flow_rate": (0.0, 1.261804),
    "chiller_electric_power": (0.0, 5000000.0),
    "chiller_electric_current": (0.0, 2000.0),
    "cooling_valve_position_command": (0.0, 100.0),
    "heating_valve_position_command": (0.0, 100.0),
    "economizer-damper": (0.0, 100.0),
    "oa-damper": (0.0, 100.0),
    "damper_position": (0.0, 100.0),
    "valve": (0.0, 100.0),
    "fan-speed-feedback": (0.0, 100.0),
    "pump-speed-feedback": (0.0, 100.0),
}


def normalize(series, role, semantic, binding) -> tuple[Any, Any, dict[str, Any]]:
    raw = series.copy()
    kind = family(role)
    null = raw.isna()
    reason = pd.Series("", index=raw.index, dtype=object).mask(null, "NULL")
    valid = ~null
    number = pd.to_numeric(raw, errors="coerce")
    policy = lookup(role)
    categorical = (
        kind in {"status", "command"}
        or role in STATUS
        or role in COMMAND
        or (policy is not None and policy["carrier"] == "signal")
        or binding.get("carrier") == "signal"
    )
    if categorical:
        accepted = raw.map(
            lambda v: source_text(v).strip().lower()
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
        wrong = (
            ~null
            & number.isna()
            & ~raw.map(lambda v: isinstance(v, (bool, np.bool_)))
            & ~accepted.fillna(False)
        )
    else:
        wrong = ~null & number.isna()
    reason = reason.mask(wrong, "NON_NUMERIC")
    valid &= ~wrong
    if semantic is not None:
        for code in ("NULL", "NON_NUMERIC", "NON_FINITE"):
            selected = semantic == code
            reason = reason.mask(selected, code)
            valid &= ~selected
    quantity = policy["quantity"] if policy is not None else binding.get("quantity")
    markers = binding.get("missingValues", ())
    if not markers and quantity == "temperature":
        markers = (999.0, 888.0, -999.0, 9999.0, -9999.0)
    sentinel = pd.Series(False, index=raw.index)
    for marker in markers:
        sentinel |= number == marker
    reason = reason.mask(sentinel, "SENTINEL")
    valid &= ~sentinel
    command = role in COMMAND or role.endswith("-cmd")
    bounds = binding.get(
        "qualityBounds",
        (0.0, 100.0)
        if categorical and command
        else None
        if categorical
        else BOUNDS.get(role, BOUNDS.get(kind))
        if policy is not None
        else None,
    )
    if bounds is not None:
        low, high = bounds
        outside = pd.Series(False, index=raw.index)
        if low is not None:
            outside |= number < low
        if high is not None:
            outside |= number > high
        if quantity in ("volume-flow", "power", "current") and low is not None and low >= 0:
            negative = number < 0
            reason = reason.mask(negative & valid, "IMPOSSIBLE_FOR_ROLE")
            valid &= ~negative
        reason = reason.mask(outside & valid, "OUT_OF_RANGE")
        valid &= ~outside
    # Numeric projection is for owned comparisons/counts only. Preserve the
    # original Boolean/number signal carrier through physical cleanup.
    normalized = raw.where(valid) if categorical else number.where(valid, np.nan)
    count = int(valid.sum())
    n = max(len(valid), 1)
    counts = {}
    for code in reason[reason != ""]:
        counts[str(code)] = counts.get(str(code), 0) + 1
    first = last = None
    if count and isinstance(valid.index, pd.DatetimeIndex):
        labels = valid.index[valid]
        first, last = str(labels[0]), str(labels[-1])
    confidence = max(0.0, min(1.0, count / n * (1.0 - 0.5 * counts.get("SENTINEL", 0) / n)))
    return (
        normalized,
        valid,
        dict(
            role=role,
            valid_sample_count=count,
            invalid_sample_count=int((~valid).sum()),
            valid_coverage=round(float(count / n), 4),
            reason_counts=counts,
            first_valid_timestamp=first,
            last_valid_timestamp=last,
            quality_confidence=round(float(confidence), 4),
        ),
    )


def assess(frame, required, optional) -> tuple[dict[str, Any], dict[str, Any]]:
    roles = tuple(dict.fromkeys((*required, *optional, *PROOF_ROLES)))
    reasons = frame.attrs.get("_canonical_numeric_reasons", {})
    bindings = frame.attrs.get("_canonical_binding", {})
    role_units = frame.attrs.get("role_units") or {}
    records, cleaned, counts = {}, {}, {}
    valid_total = invalid_total = 0
    any_valid = pd.Series(False, index=frame.index)
    for role in roles:
        if role not in frame:
            continue
        _ = role_units.get(role)
        column, valid, record = normalize(
            frame[role], role, reasons.get(role), bindings.get(role, {})
        )
        cleaned[role] = column
        records[role] = record
        any_valid = any_valid | valid
        valid_total += record["valid_sample_count"]
        invalid_total += record["invalid_sample_count"]
        for code, count in record["reason_counts"].items():
            counts[code] = counts.get(code, 0) + count
    first = last = None
    if any_valid.any() and isinstance(frame.index, pd.DatetimeIndex):
        labels = frame.index[any_valid]
        first, last = str(labels[0]), str(labels[-1])
    confidence = (
        round(float(min(r["quality_confidence"] for r in records.values())), 4) if records else 1.0
    )
    return dict(
        valid_sample_count=valid_total,
        invalid_sample_count=invalid_total,
        valid_coverage=round(valid_total / max(valid_total + invalid_total, 1), 4),
        reason_counts=counts,
        first_valid_timestamp=first,
        last_valid_timestamp=last,
        quality_confidence=confidence,
        roles=records,
    ), cleaned
