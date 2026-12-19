"""Canonical role aliases and point-proof precedence from literal source data."""

from .typing_helpers import numeric
import json
from typing import Any, cast
import pandas as pd
from .limits import DATA

DOCUMENT = json.loads((DATA / "openfdd-roles.json").read_text())
CANONICAL = {row["role"] for row in DOCUMENT["roles"]}
AMBIGUOUS = frozenset(DOCUMENT.get("ambiguous_legacy_names") or {})
ALIASES: dict[str, str] = {}
for row in DOCUMENT["roles"]:
    for name in [*row.get("legacy_keys", []), *row.get("aliases", [])]:
        if name not in AMBIGUOUS and name != row["role"]:
            ALIASES[name] = row["role"]
for key, column in json.loads((DATA / "pandas_column_aliases.json").read_text()).items():
    canonical = ALIASES.get(key)
    if canonical is not None and key not in AMBIGUOUS:
        for name in (key, column):
            if name not in AMBIGUOUS and name not in ALIASES and (name != canonical):
                ALIASES[name] = canonical


def renamed(frame: pd.DataFrame) -> pd.DataFrame:
    mapping = {}
    for column in frame.columns:
        key = str(column)
        if key not in CANONICAL and key in ALIASES and (ALIASES[key] not in frame.columns):
            mapping[column] = ALIASES[key]
    result = frame.rename(columns=mapping) if mapping else frame
    result.attrs.update(frame.attrs)
    return result


def proof(frame: pd.DataFrame, own_roles: dict[str, list[str]]) -> tuple[pd.Series | None, str]:
    if "operating_status" in frame.columns and frame["operating_status"].notna().any():
        return (numeric(frame["operating_status"]), "operating_status")
    if frame.attrs.get("run_proof_resolved"):
        return (None, "")
    for group in ("status", "command"):
        for role in own_roles[group]:
            column = ALIASES.get(role, role)
            if column in frame.columns and frame[column].notna().any():
                return (numeric(frame[column]), column)
    return (None, "")


def proof_mask(
    frame: pd.DataFrame, parameters: dict, own_roles: dict, threshold: float
) -> pd.Series:
    value = parameters.get("require_run_proof", parameters.get("require_operational_gate", 1.0))
    try:
        if float(cast(Any, value)) < 0.5:
            return pd.Series(True, index=frame.index)
    except (TypeError, ValueError):
        pass
    series, _ = proof(frame, own_roles)
    if series is None:
        return pd.Series(False, index=frame.index)
    return series.fillna(0).gt(threshold).reindex(frame.index).fillna(False)
