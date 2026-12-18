"""Only the independently frozen seventeen R capability byte pairs may project."""

import hashlib
import json
from pathlib import Path

PROPOSAL = Path("docs/evidence/aircx-r-native-20261216/_generated/combined-card-proposal-lexical")
INDEX_SHA = "f762304820aed01c451669cd631398bf2f4895b1450f2e47f24ddff7116a65c5"
CONDITIONS = (
    "air.high-duct-pressure",
    "air.high-sat",
    "air.low-duct-pressure",
    "air.low-sat",
    "air.no-pressure-target-reset",
    "air.no-sat-target-reset",
    "air.unoccupied-fan-operation",
    "econ.excess-outdoor-intake",
    "econ.insufficient-economizing",
    "econ.insufficient-outdoor-intake",
    "econ.temperature-sensor-inconsistency",
    "econ.unnecessary-economizing",
    "hw.high-loop-pressure",
    "hw.high-supply-water-temperature",
    "hw.low-water-delta-t",
    "hw.no-loop-pressure-target-reset",
    "hw.no-supply-water-target-reset",
)
CARDS = {f"rules/aircx/{condition}/card.yaml" for condition in CONDITIONS}
R_PATH = "packages/r/R/aircx-api.R"
NOTES = (
    "Handwritten native R completed-window batch API with explicit commissioned "
    "aircx_binding and complete literal-authority comparisons; no canonical "
    "raw/confirmed projection."
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def pair(root, record):
    relative = record["path"]
    before = (root / PROPOSAL / "preimages" / relative).read_bytes()
    after = (root / PROPOSAL / "postimages" / relative).read_bytes()
    if sha(before) != record["beforeSha256"] or sha(after) != record["proposedSha256"]:
        raise ValueError("AIRCx R frozen byte pair drift")
    old_text, new_text = before.decode("utf-8"), after.decode("utf-8")
    a, b = record["beforeRCharacterSpan"]
    c, d = record["afterRCharacterSpan"]
    if old_text[:a] != new_text[:c] or old_text[b:] != new_text[d:]:
        raise ValueError("AIRCx R admission changed bytes outside its capability")
    old_r, new_r = json.loads(old_text[a:b]), json.loads(new_text[c:d])
    if old_r["status"] != "not_implemented" or old_r["path"] is not None:
        raise ValueError("AIRCx R preimage is not unavailable")
    expected = dict(old_r, status="implemented", path=R_PATH, notes=NOTES)
    if new_r != expected:
        raise ValueError("AIRCx R admission changed an undeclared capability field")
    old, new = json.loads(before), json.loads(after)
    if old["id"] != record["id"] or new["id"] != record["id"]:
        raise ValueError("AIRCx R card identity drift")
    if old["implementations"]["r"] != old_r or new["implementations"]["r"] != new_r:
        raise ValueError("AIRCx R frozen spans do not identify the capability")
    old["implementations"]["r"] = new_r
    if old != new:
        raise ValueError("AIRCx R admission changed other card content")
    return before, after


def inventory(root):
    body = (root / PROPOSAL / "receipt.json").read_bytes()
    if sha(body) != INDEX_SHA:
        raise ValueError("AIRCx R custody receipt drift")
    rows = json.loads(body)["cards"]
    cards = {row["path"]: row for row in rows}
    if len(rows) != 17 or set(cards) != CARDS:
        raise ValueError("AIRCx R custody membership drift")
    for relative, record in cards.items():
        if record["id"] != "aircx." + relative.split("/")[2]:
            raise ValueError("AIRCx R custody identity drift")
        pair(root, record)
    return cards


def preserves_card(root, relative, original_sha):
    if relative not in CARDS:
        return False
    try:
        record = inventory(root)[relative]
        before, after = pair(root, record)
        current = (root / relative).read_bytes()
        if current not in (before, after):
            from scripts.aircx_sql_custody import before_sql_bytes

            current = before_sql_bytes(root, relative, current)
        return original_sha == record["beforeSha256"] and current in (before, after)
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return False


def historical_bytes(root, path):
    relative = path.relative_to(root).as_posix()
    if relative not in CARDS:
        return path.read_bytes()
    record = inventory(root)[relative]
    if not preserves_card(root, relative, record["beforeSha256"]):
        raise ValueError(f"Unreviewed AIRCx R card change: {relative}")
    return pair(root, record)[0]


def custody_paths(root):
    """Exact closed authority dependencies for private mutation fixtures."""
    inventory(root)
    return [root / PROPOSAL / "receipt.json"] + [
        root / PROPOSAL / phase / relative
        for phase in ("preimages", "postimages")
        for relative in sorted(CARDS)
    ]
