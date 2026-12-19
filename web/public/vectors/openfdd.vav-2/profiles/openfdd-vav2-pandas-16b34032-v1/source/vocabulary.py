"""Owned original role metadata with native alias resolution; unknown columns stay reachable."""

from pathlib import Path
from functools import lru_cache
import json
import warnings
import pandas as pd


@lru_cache(maxsize=1)
def roles():
    path = Path(__file__).parent / "_data/openfdd-roles.json"
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def names():
    return {row["role"]: row for row in roles()["roles"]}


@lru_cache(maxsize=1)
def aliases():
    document = roles()
    ambiguous = frozenset(document.get("ambiguous_legacy_names") or {})
    output = {}
    for row in document["roles"]:
        for key in list(row.get("legacy_keys") or []) + list(row.get("aliases") or []):
            if key not in ambiguous and key != row["role"]:
                output[key] = row["role"]
    path = Path(__file__).parent / "_data/pandas_column_aliases.json"
    if path.is_file():
        for key, column in json.loads(path.read_text(encoding="utf-8")).items():
            role = output.get(key)
            if not role or key in ambiguous:
                continue
            for alias in (key, column):
                if alias not in ambiguous and alias not in output and alias != role:
                    output[alias] = role
    return output


def rename_columns(frame, *, warn=True):
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("rename_columns expects a DataFrame")
    mapping = {}
    for column in frame.columns:
        spelling = str(column)
        if spelling in names():
            continue
        mapped = aliases().get(spelling)
        if mapped and mapped not in frame.columns:
            mapping[column] = mapped
    if mapping and warn:
        pairs = sorted(mapping.items(), key=lambda item: str(item[0]))
        warnings.warn(
            "legacy role columns renamed to canonical roles (removed in 6.0): "
            + ", ".join(f"{old} -> {new}" for old, new in pairs),
            DeprecationWarning,
            stacklevel=2,
        )
    return frame.rename(columns=mapping) if mapping else frame


@lru_cache(maxsize=1)
def weather_roles():
    return frozenset(
        row["role"]
        for row in roles()["roles"]
        if (row.get("haystack") or {}).get("binding_scope") == "weather"
    )
