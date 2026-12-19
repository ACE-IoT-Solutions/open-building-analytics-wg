"""Pinned explicit known quantity/carrier map; legacy policy remains commissioned."""

import json
from pathlib import Path

DOCUMENT = json.loads((Path(__file__).parent / "_data/known-quantities.json").read_text())
KNOWN = DOCUMENT["known"]
LEGACY = frozenset(DOCUMENT["unresolvedLegacy"])
QUANTITY_UNITS = {
    "temperature": "degC",
    "temperature-difference": "K",
    "pressure": "Pa",
    "volume-flow": "m3/s",
    "power": "W",
    "current": "A",
    "percent": "%",
    "dimensionless": "1",
    "relative-humidity": "1",
    "numeric-signal": "1",
    "opaque-observation": "1",
}


def lookup(role):
    return KNOWN.get(role)
