"""Preserve only the exact reviewed R12 metadata card/notes postimages."""

import hashlib
import json
from pathlib import Path

EVIDENCE = Path("docs/evidence/r12-card-custody-proposal-20261217/_generated")
PROPOSAL_SHA = "bf4caa810e4ba688c2f7b01485f06fb4f5bbf7363dda68001a7918e02788c0e2"


def sha(body):
    return hashlib.sha256(body).hexdigest()


def safe_file(root, relative):
    """Declared witnesses and current files must be regular, nonaliased paths."""
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe R12 custody path")
    current = Path(root)
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("Aliased R12 custody witness")
    if not current.is_file():
        raise ValueError("Missing R12 custody witness")
    return current.read_bytes()


def preserves_metadata(root, relative, original_sha):
    """Unknown original SHA or any current/witness mutation receives no exception."""
    try:
        proposal = safe_file(root, EVIDENCE / "proposal.json")
        if sha(proposal) != PROPOSAL_SHA:
            return False
        rows = json.loads(proposal)["records"]
        if len(rows) != 22 or len({row["path"] for row in rows}) != 22:
            return False
        matches = [row for row in rows if row["path"] == relative]
        if len(matches) != 1:
            return False
        row = matches[0]
        if original_sha != row["beforeSha256"]:
            return False
        before = safe_file(root, EVIDENCE / "before" / relative)
        after = safe_file(root, EVIDENCE / "proposed" / relative)
        current = safe_file(root, relative)
        if current != after:
            from scripts.source_sql_custody import before_sql_bytes

            current = before_sql_bytes(root, relative, current)
        return (
            sha(before) == original_sha and sha(after) == row["proposedSha256"] and current == after
        )
    except (OSError, ValueError, KeyError, TypeError):
        return False


def historical_bytes(root, relative):
    """Return only an authenticated original or reviewed postimage's exact preimage."""
    proposal = safe_file(root, EVIDENCE / "proposal.json")
    if sha(proposal) != PROPOSAL_SHA:
        raise ValueError("R12 historical index differs")
    rows = json.loads(proposal)["records"]
    if len(rows) != 22 or len({row["path"] for row in rows}) != 22:
        raise ValueError("R12 historical membership differs")
    matches = [row for row in rows if row["path"] == relative]
    if len(matches) != 1:
        raise ValueError("Unknown R12 historical member")
    row = matches[0]
    current = safe_file(root, relative)
    before = safe_file(root, EVIDENCE / "before" / relative)
    if sha(before) != row["beforeSha256"]:
        raise ValueError("R12 historical original differs")
    if current != before and not preserves_metadata(root, relative, row["beforeSha256"]):
        raise ValueError("Unreviewed R12 historical member")
    return before
