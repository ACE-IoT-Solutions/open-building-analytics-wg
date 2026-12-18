"""Exact reviewed SQL3 metadata projection, never arbitrary foreign-field stripping."""

import hashlib
import json
from pathlib import Path

PLAN = Path("docs/evidence/vpacc-sql-production-source-20261217/_generated")
INDEX = PLAN / "cards-proposal.json"
INDEX_SHA = "30eb977924b44693627335ca7cd4a516e2280e858388f3b88008d64c81d94132"
NAMES = ("airflow", "zone-temperature", "reheat-differential")
IDS = {"vpacc." + name for name in NAMES}
CARDS = {"rules/vpacc/" + name + "/card.yaml" for name in NAMES}
NOTES = (
    "Native SQL original-order 60-second batch VPACC with explicit commissioned binding/calibration "
    "and complete CUSUM diagnostics; explicit PostgreSQL/DuckDB profiles. Current corpus-bound "
    "reports determine verification. Educational screening, not commissioned control."
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def query_path(name):
    return "packages/sql/vpacc/rules/" + name + ".sql"


def block(value):
    return (
        '    "sql": ' + json.dumps(value, indent=2, ensure_ascii=True).replace("\n", "\n    ")
    ).encode()


def promoted_bytes(before, name):
    card = json.loads(before)
    if name not in NAMES or card["id"] != "vpacc." + name or card["family"] != "vpacc":
        raise ValueError("VPACC SQL identity differs")
    old = card["implementations"]["sql"]
    if old["status"] != "not_implemented" or old["path"] is not None:
        raise ValueError("VPACC SQL preimage must be unavailable")
    new = dict(old, status="implemented", path=query_path(name), notes=NOTES)
    if before.count(block(old)) != 1:
        raise ValueError("VPACC SQL block is not unique")
    result = before.replace(block(old), block(new), 1)
    card["implementations"]["sql"] = new
    if json.loads(result) != card:
        raise ValueError("VPACC SQL altered another field")
    return result


def inventory(root):
    root = Path(root)
    raw = (root / INDEX).read_bytes()
    if sha(raw) != INDEX_SHA:
        raise ValueError("VPACC SQL custody index differs")
    d = json.loads(raw)
    rows = d["cards"]
    if (
        len(rows) != 3
        or {r["id"] for r in rows} != IDS
        or {r["path"] for r in rows} != CARDS
        or d["notes"] != NOTES
    ):
        raise ValueError("VPACC SQL custody membership differs")
    for r in rows:
        name = r["id"].removeprefix("vpacc.")
        if r["path"] != "rules/vpacc/" + name + "/card.yaml" or r["queryPath"] != query_path(name):
            raise ValueError("VPACC SQL path/identity differs")
        before = (root / PLAN / "card-before" / r["path"]).read_bytes()
        after = (root / PLAN / "card-proposed" / r["path"]).read_bytes()
        if (
            sha(before) != r["before"]
            or sha(after) != r["proposed"]
            or after != promoted_bytes(before, name)
        ):
            raise ValueError("VPACC SQL whole-card custody differs")
    return {r["path"]: r for r in rows}


def before_sql_bytes(root, relative, current):
    if relative not in CARDS or not (Path(root) / INDEX).is_file():
        return current
    r = inventory(root)[relative]
    before = (Path(root) / PLAN / "card-before" / relative).read_bytes()
    if current == before:
        return current
    if (
        sha(current) == r["proposed"]
        and current == (Path(root) / PLAN / "card-proposed" / relative).read_bytes()
    ):
        return before
    target = json.loads(current)["implementations"]["sql"]
    if target["status"] == "not_implemented" and target["path"] is None:
        return current
    raise ValueError("Unreviewed VPACC SQL capability")


def custody_paths(root):
    rows = inventory(root)
    return [Path(root) / INDEX] + [
        Path(root) / PLAN / lane / p
        for p in sorted(rows)
        for lane in ("card-before", "card-proposed")
    ]
