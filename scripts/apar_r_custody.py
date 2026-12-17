"""Exact R28 capability projection; preserve every other raw card byte."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

PREIMAGES = Path("docs/evidence/apar-r-native-20261216/_generated/custody-preimages")
AUTHORITY = Path("docs/evidence/apar-r-native-20261216/_generated/authority-before.json")
INDEX_SHA = "f9b720c568a70febcc9af5b875f46a5c74cbd762408eef1882292105f4be6609"
AUTHORITY_SHA = "c22fdf4ce7902dbe2d2379821f9d6db707d21468dbeb5c74b71943716517c370"
CARDS = {f"rules/apar/r{number:02}/card.yaml" for number in range(1, 29)}
R_PATH = "packages/r/R/apar-api.R"
NOTES = (
    "Handwritten APAR batch kernel with explicit qualified hardware/context binding; "
    "current corpus-bound matrix determines verification. No streaming or field-validation claim."
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def inventory(root):
    body = (root / PREIMAGES / "index.json").read_bytes()
    authority = (root / AUTHORITY).read_bytes()
    if sha(body) != INDEX_SHA or sha(authority) != AUTHORITY_SHA:
        raise ValueError("APAR R custody inventory drift")
    document, original = json.loads(body), json.loads(authority)
    cards = document["cards"]
    if set(cards) != CARDS or document["authorityBeforeSha256"] != AUTHORITY_SHA:
        raise ValueError("APAR R custody membership drift")
    for relative, record in cards.items():
        if record["before"] != original["files"][relative]["sha256"]:
            raise ValueError("APAR R preimage differs from original author pin")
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
        raise ValueError("APAR R preimage capability is not unavailable")
    old_block = capability_block(capability)
    if before.count(old_block) != 1:
        raise ValueError("APAR R preimage capability block is not unique")
    qualified = deepcopy(capability)
    qualified.update(path=R_PATH, status="implemented", notes=NOTES)
    # Whole-card serialization changes preserved 5.0e-324 spelling. This block
    # has no numbers; replace it alone and retain all other lexical source bytes.
    result = before.replace(old_block, capability_block(qualified), 1)
    document["implementations"]["r"] = qualified
    if json.loads(result) != document:
        raise ValueError("APAR R capability replacement changed another field")
    return result


def preserves_card(root, relative, original_sha):
    if relative not in CARDS:
        return False
    try:
        record = inventory(root)[relative]
        before = (root / PREIMAGES / relative).read_bytes()
        from scripts.apar_axon_custody import before_axon_bytes

        current = before_axon_bytes(root, relative, (root / relative).read_bytes())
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
        raise ValueError(f"Unreviewed APAR R card change: {relative}")
    return (root / PREIMAGES / relative).read_bytes()


def custody_paths(root):
    """Complete frozen dependencies for isolated mutation fixtures, without Git."""
    inventory(root)
    paths = [root / AUTHORITY, root / PREIMAGES / "index.json"] + [
        root / PREIMAGES / relative for relative in sorted(CARDS)
    ]
    from scripts.apar_axon_custody import INDEX, custody_paths as axon_paths

    if (root / INDEX).is_file():
        paths.extend(axon_paths(root))
    return paths
