"""Invert the exact owned two-role admission without hiding unknown role edits."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AFTER = "d7aaed4d9904b0c2bcd6ae4a69234c3e7a67cee5687424918a580e92d86962e9"
BEFORE = "4032a1646de94791dc5fe5576f53cbe3874d302d2e8ef79875f820686a688769"
WITNESS = "docs/evidence/zone-comfort-native-20261218/shared-inverse/roles/after.json"


def canonical(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def before_terminal_setback_roles(document):
    if canonical(document) != AFTER:
        return document
    path = ROOT / WITNESS
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError("Aliased pre-terminal role witness")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BEFORE:
        raise ValueError("Pre-terminal role witness differs")
    prior = json.loads(raw)
    proposals = json.loads((ROOT / "spec/terminal-setback/v1/role-proposals.json").read_bytes())
    expected = deepcopy(prior)
    for row in proposals["roles"]:
        row = deepcopy(row)
        row["extensionStatus"] = (
            "Authored local Source-profile role; no automatic ontology or commissioning claim."
        )
        expected["roles"].append(row)
    if canonical(expected) != AFTER or expected != document:
        raise ValueError("Terminal role admission is not the exact two-role addition")
    return prior
