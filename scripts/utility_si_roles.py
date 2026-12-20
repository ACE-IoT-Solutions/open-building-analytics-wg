"""Preserve historical role custody for the exact two-role utility addition."""

import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = "docs/evidence/utility-si-canonical-integration-20261218/_generated/roles"
AFTER = "aae19c98d3576730d01f7343819fd1f53efc1fb8b596e1efd18d540bd8d64d61"
BEFORE_GZIP = "84a5fb3ce2f14b363ed87217a6362ce3f2ee4c3a89f9a80ced60c805a60f819e"
AFTER_GZIP = "32a89bdf77b70f017fa90a7cb81f20bb389ced0805f0e9c111ad0300eea7836e"


def canonical(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def before_utility_si_roles(value):
    from scripts.zone_comfort.inverse import before_zone_roles

    value = before_zone_roles(value)
    """Unknown edits remain unchanged and fail the existing historical checks."""
    if canonical(value) != AFTER:
        return value

    def witness(name, expected):
        path = ROOT / EVIDENCE / name
        if any(part.is_symlink() for part in (path, *path.parents)):
            raise ValueError("Aliased utility role witness")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Utility role witness differs")
        return json.loads(gzip.decompress(raw))

    after = witness("proposed.json.gz", AFTER_GZIP)
    before = witness("before.json.gz", BEFORE_GZIP)
    if after != value:
        raise ValueError("Utility role postimage differs")
    return before
