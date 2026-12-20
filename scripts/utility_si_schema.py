"""Invert only the exact whole utility schema postimage; preserve unknown edits."""

import gzip
import hashlib
import json
from pathlib import Path

BEFORE_GZIP_SHA256 = "95df26d4567bc30275c14ced0f60a32fc8fa4c59be2554e406b5f4d66c43eb91"
AFTER_GZIP_SHA256 = "ccd6282975df27891a3e3905e03c8dfc56cbadd26cd01f6bd8e048a67690fdcd"


def before_utility_si_schema(value):
    from scripts.zone_comfort.inverse import before_zone_schema

    value = before_zone_schema(value)
    root = Path(__file__).resolve().parents[1]
    folder = root / "docs/evidence/utility-si-canonical-integration-20261218/_generated/schema"

    def witness(name, digest):
        path = folder / name
        for part in (path, *path.parents):
            if part.is_symlink():
                raise ValueError("Aliased utility schema witness")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Utility schema witness differs")
        return json.loads(gzip.decompress(raw))

    after = witness("proposed.json.gz", AFTER_GZIP_SHA256)
    before = witness("before.json.gz", BEFORE_GZIP_SHA256)

    def canonical(data):
        return json.dumps(data, sort_keys=True, separators=(",", ":"))

    return before if canonical(value) == canonical(after) else value
