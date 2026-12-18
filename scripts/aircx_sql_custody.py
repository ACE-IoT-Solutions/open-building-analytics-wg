"""Authenticate exact seventeen SQL capability byte pairs, preserving every other byte."""

import hashlib
import json
from pathlib import Path

PLAN = Path("docs/evidence/aircx-sql-production-source-20261218/_generated")
INDEX = PLAN / "cards-proposal.json"
INDEX_SHA = "520072eac58ce4d9cfae9d7640a28ea75999be6e7a876b27fa0f0970c7d7b6b4"
NAMES = (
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
IDS = {"aircx." + name for name in NAMES}
CARDS = {"rules/aircx/" + name + "/card.yaml" for name in NAMES}
NOTES = (
    "Native SQL completed-window AIRCx batch screening with explicit commissioned bindings, "
    "frozen IANA 2025b calendar data and full ten-field results; explicit PostgreSQL/DuckDB "
    "backends. Educational reference logic, not commissioned control."
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def query_path(name):
    if name not in NAMES:
        raise ValueError("Unknown AIRCx SQL condition")
    return "packages/sql/aircx/rules/" + name + ".sql"


def pair(root, row):
    before = (root / PLAN / "card-before" / row["path"]).read_bytes()
    after = (root / PLAN / "card-proposed" / row["path"]).read_bytes()
    if sha(before) != row["before"] or sha(after) != row["proposed"]:
        raise ValueError("AIRCx SQL frozen card bytes differ")
    old_text, new_text = before.decode("utf-8"), after.decode("utf-8")
    a, b = row["beforeSpan"]
    c, d = row["afterSpan"]
    if old_text[:a] != new_text[:c] or old_text[b:] != new_text[d:]:
        raise ValueError("AIRCx SQL changed bytes outside its capability")
    old, new = json.loads(before), json.loads(after)
    old_cap, new_cap = json.loads(old_text[a:b]), json.loads(new_text[c:d])
    if old["id"] != row["id"] or new["id"] != row["id"]:
        raise ValueError("AIRCx SQL card identity differs")
    if old["implementations"]["sql"] != old_cap or new["implementations"]["sql"] != new_cap:
        raise ValueError("AIRCx SQL spans do not own the capability")
    if old_cap["status"] != "not_implemented" or old_cap["path"] is not None:
        raise ValueError("AIRCx SQL preimage is not unavailable")
    if new_cap != dict(old_cap, status="implemented", path=row["queryPath"], notes=NOTES):
        raise ValueError("AIRCx SQL capability differs")
    old["implementations"]["sql"] = new_cap
    if old != new:
        raise ValueError("AIRCx SQL changed other card fields")
    return before, after


def inventory(root):
    root = Path(root)
    body = (root / INDEX).read_bytes()
    if sha(body) != INDEX_SHA:
        raise ValueError("AIRCx SQL custody index differs")
    value = json.loads(body)
    rows = value["cards"]
    if (
        len(rows) != 17
        or {r["path"] for r in rows} != CARDS
        or {r["id"] for r in rows} != IDS
        or value["notes"] != NOTES
    ):
        raise ValueError("AIRCx SQL closed membership differs")
    for row in rows:
        name = row["id"].removeprefix("aircx.")
        if row["path"] != "rules/aircx/" + name + "/card.yaml" or row["queryPath"] != query_path(
            name
        ):
            raise ValueError("AIRCx SQL identity/path pair differs")
        pair(root, row)
    return {row["path"]: row for row in rows}


def before_sql_bytes(root, relative, current):
    if relative not in CARDS:
        return current
    row = inventory(root)[relative]
    before, after = pair(Path(root), row)
    if current not in (before, after):
        raise ValueError("Unreviewed AIRCx SQL card change")
    return before


def preserves_card(root, relative, original_sha):
    if relative not in CARDS:
        return False
    try:
        current = (Path(root) / relative).read_bytes()
        before = before_sql_bytes(root, relative, current)
        if sha(before) == original_sha:
            return True
        # The separately authenticated R admission remains owned by its original custody gate.
        from scripts.aircx_r_custody import inventory as r_inventory, pair as r_pair

        row = r_inventory(Path(root))[relative]
        r_before, r_after = r_pair(Path(root), row)
        return before == r_after and sha(r_before) == original_sha
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return False


def custody_paths(root):
    inventory(root)
    return [Path(root) / INDEX] + [
        Path(root) / PLAN / lane / relative
        for relative in sorted(CARDS)
        for lane in ("card-before", "card-proposed")
    ]
