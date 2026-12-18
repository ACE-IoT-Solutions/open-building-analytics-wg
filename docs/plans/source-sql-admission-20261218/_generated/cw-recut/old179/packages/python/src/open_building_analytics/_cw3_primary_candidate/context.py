"""Private own-source role aliases and fixed CHILLER context, not model inference.

Projection input metadata are exact16b roles/old column aliases with source pins
and MIT notice. No original executable code or caller-supplied descriptor is used.
"""

import hashlib
import json
import warnings
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA_SHA = "8343a0b2380884437cd77c0c00b28e9b974e1f6f38b39e8eeb0b39abd8a1d938"


@lru_cache(maxsize=1)
def role_index() -> tuple[frozenset[str], dict[str, str]]:
    body = Path(__file__).with_name("source_metadata.json").read_bytes()
    if hashlib.sha256(body).hexdigest() != DATA_SHA:
        raise RuntimeError("Private primary role metadata custody changed")
    metadata = json.loads(body)
    document = metadata["roles"]
    ambiguous = frozenset(document.get("ambiguous_legacy_names") or {})
    names = frozenset(record["role"] for record in document["roles"])
    aliases = {}
    for record in document["roles"]:
        for name in list(record.get("legacy_keys") or []) + list(record.get("aliases") or []):
            if name not in ambiguous and name != record["role"]:
                aliases[name] = record["role"]
    for name, previous in metadata["previousColumns"].items():
        canonical = aliases.get(name)
        if not canonical or name in ambiguous:
            continue
        for alias in (name, previous):
            if alias not in ambiguous and alias not in aliases and alias != canonical:
                aliases[alias] = canonical
    return names, aliases


def rename(frame: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("rename_columns expects a DataFrame")
    names, aliases = role_index()
    replacements = {}
    for column in frame.columns:
        key = str(column)
        if key in names:
            continue
        canonical = aliases.get(key)
        if canonical and canonical not in frame.columns:
            replacements[column] = canonical
    if replacements:
        rendered = ", ".join(
            f"{old} -> {new}"
            for old, new in sorted(replacements.items(), key=lambda pair: str(pair[0]))
        )
        warnings.warn(
            "legacy role columns renamed to canonical roles (removed in 6.0): " + rendered,
            DeprecationWarning,
            stacklevel=2,
        )
        return frame.rename(columns=replacements)
    return frame
