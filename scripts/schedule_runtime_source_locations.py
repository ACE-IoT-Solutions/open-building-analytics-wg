"""Resolve eight preserved source witnesses without changing original manifests."""

import hashlib
import json
from pathlib import Path

OVERLAY = "docs/evidence/openfdd-schedule-runtime-metadata-20261215/source-location-overlay.json"


def source_path(root: Path, relative: str) -> Path:
    """Resolve an original path only through a hash-bound exact location entry."""
    entries = json.loads((root / OVERLAY).read_text())["members"]
    match = next((item for item in entries if item["path"] == relative), None)
    if match is None:
        return root / relative
    path = root / match["archivedPath"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != match["sha256"]:
        raise ValueError(f"Changed preserved source: {relative}")
    return path
