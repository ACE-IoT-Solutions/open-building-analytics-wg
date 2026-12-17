"""Historical registered metadata bytes, distinct from current profile availability."""

import hashlib
from pathlib import Path

PREIMAGES = Path("docs/evidence/chw1-profile-admission-20261217/_generated/unavailable-preimages")
UNAVAILABLE = {
    "rules/openfdd/chw-1/card.yaml": "ab678d40c82f0a49cea69ab4e05db655516fad646a9d1cf2200d251d99ba8f07",
    "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json": "4978c13510ce3feff5e3b3691b248775da28ff170d4b07773bcaff6563f8c103",
    "spec/evaluation-profiles/registry.json": "1f47658de1526b2dcb3b8c611f57eca97343d35f83e57d2adab96d5a7e76b1d4",
}


def unavailable_bytes(root):
    """Read preserved originals; old isolated metadata roots may own them directly."""
    root = Path(root)
    result = {}
    for name, expected in UNAVAILABLE.items():
        preserved = root / PREIMAGES / name
        body = (preserved if preserved.is_file() else root / name).read_bytes()
        if hashlib.sha256(body).hexdigest() != expected:
            raise ValueError("Historical registered unavailable metadata differs: " + name)
        result[name] = body
    return result
