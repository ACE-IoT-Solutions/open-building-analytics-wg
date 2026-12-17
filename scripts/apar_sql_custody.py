"""Exact APAR28 SQL metadata overlay; no scientific evaluation."""

import hashlib
import json
from pathlib import Path

PLAN = Path("docs/evidence/apar-sql-native-20261217/_generated/integration-proposal")
INDEX = PLAN / "cards-proposal.json"
INDEX_SHA = "f5fad7e36e71b981be2b62d74a49535eb6e84aee624ddd415bb5487fac700e98"
CARDS = {f"rules/apar/r{n:02}/card.yaml" for n in range(1, 29)}
IDS = {f"apar.r{n:02}" for n in range(1, 29)}
NOTES = (
    "Handwritten native SQL APAR batch screening with explicit hardware/context binding and "
    "backend profiles; current corpus-bound reports determine verification. "
    "No streaming or field-validation claim."
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def query_path(number):
    return f"packages/sql/apar/rules/r{number:02}.sql"


def block(value):
    return (
        '    "sql": ' + json.dumps(value, indent=2, ensure_ascii=True).replace("\n", "\n    ")
    ).encode()


def promoted_bytes(before, number):
    card = json.loads(before)
    if card["id"] != f"apar.r{number:02}" or card["family"] != "apar":
        raise ValueError("APAR SQL identity differs")
    old = card["implementations"]["sql"]
    if old["status"] != "not_implemented" or old["path"] is not None:
        raise ValueError("APAR SQL preimage must be unavailable")
    new = dict(old, status="implemented", path=query_path(number), notes=NOTES)
    if before.count(block(old)) != 1:
        raise ValueError("APAR SQL source block is not unique")
    result = before.replace(block(old), block(new), 1)
    card["implementations"]["sql"] = new
    if json.loads(result) != card:
        raise ValueError("APAR SQL overlay changed another value")
    return result


def inventory(root):
    root = Path(root)
    raw = (root / INDEX).read_bytes()
    if sha(raw) != INDEX_SHA:
        raise ValueError("APAR SQL custody index differs")
    document = json.loads(raw)
    rows = document["cards"]
    if (
        len(rows) != 28
        or {r["path"] for r in rows} != CARDS
        or {r["id"] for r in rows} != IDS
        or document["notes"] != NOTES
    ):
        raise ValueError("APAR SQL custody membership differs")
    for row in rows:
        number = int(row["id"].removeprefix("apar.r"))
        if row["path"] != f"rules/apar/r{number:02}/card.yaml":
            raise ValueError("APAR SQL path/identity differs")
        before = (root / PLAN / "card-preimages" / row["path"]).read_bytes()
        after = (root / PLAN / "card-proposed" / row["path"]).read_bytes()
        if (
            sha(before) != row["before"]
            or sha(after) != row["proposed"]
            or after != promoted_bytes(before, number)
            or row["queryPath"] != query_path(number)
        ):
            raise ValueError("APAR SQL whole-card custody differs")
    return {r["path"]: r for r in rows}


def before_sql_bytes(root, relative, current):
    """Authenticate SQL bytes before older Axon/R whole-card guards."""
    if relative not in CARDS or not (Path(root) / INDEX).is_file():
        return current
    row = inventory(root)[relative]
    before = (Path(root) / PLAN / "card-preimages" / relative).read_bytes()
    if current == before:
        return current
    if sha(current) == row["proposed"]:
        after = (Path(root) / PLAN / "card-proposed" / relative).read_bytes()
        if current == after:
            return before
    # Historical R/Axon states remain subject to their own whole-card guards.
    target = json.loads(current)["implementations"]["sql"]
    if target["status"] == "not_implemented" and target["path"] is None:
        return current
    raise ValueError("Unreviewed APAR SQL capability bytes: " + relative)


def custody_paths(root):
    rows = inventory(root)
    return [Path(root) / INDEX] + [
        Path(root) / PLAN / lane / relative
        for relative in sorted(rows)
        for lane in ("card-preimages", "card-proposed")
    ]
