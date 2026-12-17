"""Invert only the reviewed complete 0.7 schema for older custody checks."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

AFTER = "538658471cd6a23014dab0a863c3331f45031cd2df9bf5226cb0acc705837d07"
BEFORE = "cda4d1c3340da3400c65fb95c989201e0c0fbe9726db65eb29538fec4c6e45f9"
RAW_BEFORE = "a22fccb40c7df27ed18bffddf32b6e55e28ec19e457ed8ef03c7841813ee53cb"
WITNESS = "docs/evidence/cw3-schema-custody-20261217/_generated/rule-card-before.json"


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
