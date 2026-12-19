"""Proposed exact schema inverse; not wired into Root or runtime admission."""

import hashlib
import json
from pathlib import Path

WITNESSES = Path(__file__).with_name("_generated") / "canonical-proposal/schema"
BEFORE = "b1446a8cc4404233daa5b5bd038dbb8de43e8be55498855eb7a228e5a26d0eb2"
AFTER = "7702afacdb94c13e93506c24136e2454fe9392e5ca0dc7b9e7afd37e7466cb0f"


def load(name, expected):
    path = WITNESSES / name
    for component in [WITNESSES, path]:
        if component.is_symlink():
            raise ValueError("Schema witness aliases are forbidden")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Schema witness drift")
    value = json.loads(raw)
    if type(value) is not dict:
        raise ValueError("Schema witness must be an object")
    return value


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()


def before_sensor_pandas_schema(value):
    """Only the whole approved after-image projects to its whole before-image."""
    before = load("before.json", BEFORE)
    after = load("proposed.json", AFTER)
    return before if canonical(value) == canonical(after) else value
