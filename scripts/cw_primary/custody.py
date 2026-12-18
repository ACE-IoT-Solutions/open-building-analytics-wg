"""Invert only the reviewed complete 0.7 schema for older custody checks."""

from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path

AFTER = "538658471cd6a23014dab0a863c3331f45031cd2df9bf5226cb0acc705837d07"
BEFORE = "cda4d1c3340da3400c65fb95c989201e0c0fbe9726db65eb29538fec4c6e45f9"
RAW_BEFORE = "a22fccb40c7df27ed18bffddf32b6e55e28ec19e457ed8ef03c7841813ee53cb"
WITNESS = "docs/evidence/cw3-schema-custody-20261217/_generated/rule-card-before.json"
ROLE_WITNESS = (
    "docs/evidence/aircx-sql-root-integration-20261218/_generated/cw-role-custody/before.json.gz"
)


def canonical(document):
    raw = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def before_primary_cw(document):
    result = deepcopy(document)
    if canonical(result) != AFTER:
        return result
    raw = (Path(__file__).resolve().parents[2] / WITNESS).read_bytes()
    if hashlib.sha256(raw).hexdigest() != RAW_BEFORE:
        raise ValueError("CW schema preimage witness drift")
    previous = json.loads(raw)
    if canonical(previous) != BEFORE:
        raise ValueError("CW schema preimage identity differs")
    return previous


def before_primary_cw_roles(document):
    """Invert only the complete reviewed 29-role addition; retain unknown edits."""
    from scripts.utility_si_roles import before_utility_si_roles

    document = before_utility_si_roles(document)
    result = deepcopy(document)
    if canonical(result) != "d733327c49aba3574244b24d4e657d896a6bcf5713cffa35d1eab16f0b9ed1f6":
        return result
    root = Path(__file__).resolve().parents[2]
    raw = gzip.decompress((root / ROLE_WITNESS).read_bytes())
    if (
        hashlib.sha256(raw).hexdigest()
        != "edb5779cdc12b43f75ccb12fb0ff0b507443171552b60c03ff365ae4be46486f"
    ):
        raise ValueError("CW role original witness differs")
    previous = json.loads(raw)
    if canonical(previous) != "debf6f5cf19adaccd7dd8bb8263160f7546d019454feebbb339db10913f0c49e":
        raise ValueError("CW role original identity differs")
    return previous
