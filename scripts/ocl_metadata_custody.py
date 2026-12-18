"""Preserve only three exact metadata transitions from the pinned OCL crosswalk."""

import hashlib
import json
from pathlib import Path

from scripts.r12_card_custody import safe_file

EVIDENCE = Path("docs/evidence/ocl-historical-custody-20261218/_generated")
INDEX_SHA = "fa913a22b504ecc790c4949e1d55cb99cbeb057e4435d42b48b5168bcef11d87"
MEMBERS = {"docs/THIRD_PARTY_NOTICES.md", "licenses/manifest.json", "rules/crosswalk.yaml"}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def inventory(root):
    raw = safe_file(root, EVIDENCE / "proposal.json")
    if sha(raw) != INDEX_SHA:
        raise ValueError("OCL historical custody index differs")
    rows = json.loads(raw)["files"]
    if len(rows) != 3 or {row["path"] for row in rows} != MEMBERS:
        raise ValueError("OCL historical custody membership differs")
    for row in rows:
        for lane in ("before", "after"):
            if sha(safe_file(root, EVIDENCE / lane / row["path"])) != row[lane]:
                raise ValueError("OCL historical metadata witness differs")
    return {row["path"]: row for row in rows}


def preserves_metadata(root, relative, original_sha):
    """No new original hashes, content mutations or aliases receive an exception."""
    if relative not in MEMBERS:
        return False
    try:
        row = inventory(root)[relative]
        return original_sha == row["before"] and sha(safe_file(root, relative)) == row["after"]
    except (OSError, ValueError, TypeError, KeyError):
        return False


def custody_paths(root):
    inventory(root)
    return [
        Path(root) / "scripts/ocl_metadata_custody.py",
        Path(root) / EVIDENCE / "proposal.json",
    ] + [
        Path(root) / EVIDENCE / lane / relative
        for relative in sorted(MEMBERS)
        for lane in ("before", "after")
    ]
