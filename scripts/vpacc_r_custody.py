"""Exact R3 capability projection; preserve every other raw card byte."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

PREIMAGES = Path("docs/evidence/vpacc-r-combined-admission-20261216/_generated/custody-preimages")
INDEX_SHA = "2fa7542fa6368730023e3a4223dea986ed128ca9f93d0fe5995b75836a98a8ea"
CARDS = {
    "rules/vpacc/airflow/card.yaml",
    "rules/vpacc/zone-temperature/card.yaml",
    "rules/vpacc/reheat-differential/card.yaml",
}
R_PATH = "packages/r/R/vpacc-api.R"
NOTES = "Explicit commissioned binding and calibration; original-order 60-second batch only, exact microsecond/grid admission and complete signed CUSUM diagnostics. Owned strict UTF-8 scalar JSON transport preserves NUL identities; typed R inputs retain strict kinds. Educational reference screening, not commissioned controls."


def sha(body):
    return hashlib.sha256(body).hexdigest()


def inventory(root):
    body = (root / PREIMAGES / "index.json").read_bytes()
    if sha(body) != INDEX_SHA:
        raise ValueError("VPACC R custody inventory drift")
    cards = json.loads(body)["cards"]
    if set(cards) != CARDS:
        raise ValueError("VPACC R custody membership drift")
    return cards


def capability_block(record):
    return (
        '    "r": '
        + json.dumps(record, indent=2, ensure_ascii=True, allow_nan=False).replace("\n", "\n    ")
    ).encode()


def promoted_bytes(before):
    document = json.loads(before)
    capability = document["implementations"]["r"]
    if capability["status"] != "not_implemented" or capability["path"] is not None:
        raise ValueError("VPACC R preimage capability is not unavailable")
    old_block = capability_block(capability)
    if before.count(old_block) != 1:
        raise ValueError("VPACC R preimage capability block is not unique")
    qualified = deepcopy(capability)
    qualified.update(path=R_PATH, status="implemented", notes=NOTES)
    # Replace this capability block alone; retain every other lexical source byte.
    result = before.replace(old_block, capability_block(qualified), 1)
    document["implementations"]["r"] = qualified
    if json.loads(result) != document:
        raise ValueError("VPACC R capability replacement changed another field")
    return result


def preserves_card(root, relative, original_sha):
    if relative not in CARDS:
        return False
    try:
        record = inventory(root)[relative]
        before = (root / PREIMAGES / relative).read_bytes()
        from scripts.vpacc_sql_custody import before_sql_bytes

        current = before_sql_bytes(root, relative, (root / relative).read_bytes())
        if original_sha != record["before"] or sha(before) != original_sha:
            return False
        if current == before:
            return True
        return sha(current) == record["after"] and current == promoted_bytes(before)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def historical_bytes(root, path):
    relative = path.relative_to(root).as_posix()
    if relative not in CARDS:
        return path.read_bytes()
    record = inventory(root)[relative]
    if not preserves_card(root, relative, record["before"]):
        raise ValueError(f"Unreviewed VPACC R card change: {relative}")
    return (root / PREIMAGES / relative).read_bytes()


def custody_paths(root):
    """Complete frozen dependencies for isolated mutation fixtures, without Git."""
    inventory(root)
    paths = [root / PREIMAGES / "index.json"] + [
        root / PREIMAGES / relative for relative in sorted(CARDS)
    ]
    from scripts.vpacc_sql_custody import INDEX, custody_paths as sql_paths

    if (root / INDEX).is_file():
        paths.extend(sql_paths(root))
    return paths


SCHEMA_BEFORE = "5e31b43a5b9cdf7f74bebf884e8e7af8cd92227f37c85e42e5c85cffa517d965"
SCHEMA_AFTER = "85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778"


def canonical_sha(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode())


def before_vpacc_r(document):
    """Peel only the whole reviewed R3 schema, leaving unknown changes detectable."""
    result = deepcopy(document)
    if canonical_sha(result) != SCHEMA_AFTER:
        return result
    branch = result["allOf"][0]["else"]["else"]["allOf"][1]["then"]["allOf"][2]["then"]
    branch["properties"]["implementations"]["properties"]["r"] = {
        "properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}
    }
    if canonical_sha(result) != SCHEMA_BEFORE:
        raise ValueError("VPACC R admission altered another schema branch")
    return result
