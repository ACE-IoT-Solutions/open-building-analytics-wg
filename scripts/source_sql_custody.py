"""Authenticate only the twelve reviewed SQL capability byte pairs."""

import hashlib
import json
from pathlib import Path

PLAN = Path("docs/plans/source-sql-admission-20261218/_generated")
INDEX_SHA = "a4cc835c6025698d8a926dd9f3ff05bc5ed93d04520b0905d07011efd5c41e61"
NOTES = (
    "Native retrospective SQL with source-profile semantics; "
    "production conformance evidence is reported separately."
)
PATHS = {
    "openfdd." + slug: "packages/sql/" + family + "/rules/" + slug + ".sql"
    for family, slugs in (
        ("schedule_runtime", ("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle")),
        ("reset_trim", ("reset-1", "trim-1")),
        ("economizer", tuple("econ-" + str(i) for i in range(1, 7))),
    )
    for slug in slugs
}
CARDS = {"rules/openfdd/" + name[8:] + "/card.yaml" for name in PATHS}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def safe_file(root, relative):
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe source SQL witness path")
    current = Path(root)
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("Aliased source SQL witness")
    if not current.is_file():
        raise ValueError("Missing source SQL witness")
    return current.read_bytes()


def pair(root, row):
    before = safe_file(root, PLAN / "before" / row["path"])
    after = safe_file(root, PLAN / "after" / row["path"])
    if sha(before) != row["before"] or sha(after) != row["proposed"]:
        raise ValueError("Source SQL card witness bytes differ")
    old_text, new_text = before.decode(), after.decode()
    a, b = row["beforeSpan"]
    c, d = row["afterSpan"]
    if old_text[:a] != new_text[:c] or old_text[b:] != new_text[d:]:
        raise ValueError("Source SQL changed bytes outside its capability")
    old, new = json.loads(before), json.loads(after)
    old_cap, new_cap = json.loads(old_text[a:b]), json.loads(new_text[c:d])
    if old["id"] != row["id"] or new["id"] != row["id"]:
        raise ValueError("Source SQL card identity differs")
    if old["implementations"]["sql"] != old_cap or new["implementations"]["sql"] != new_cap:
        raise ValueError("Source SQL spans do not own the capability")
    if old_cap["status"] != "not_implemented" or old_cap["path"] is not None:
        raise ValueError("Source SQL preimage is not unavailable")
    if new_cap != dict(old_cap, status="implemented", path=PATHS[row["id"]], notes=NOTES):
        raise ValueError("Source SQL capability delta differs")
    old["implementations"]["sql"] = new_cap
    if old != new:
        raise ValueError("Source SQL changed other card fields")
    return before, after


def inventory(root):
    raw = safe_file(root, PLAN / "proposal.json")
    if sha(raw) != INDEX_SHA:
        raise ValueError("Source SQL proposal index differs")
    value = json.loads(raw)
    rows = value["cards"]
    if (
        len(rows) != 12
        or {r["id"] for r in rows} != set(PATHS)
        or {r["path"] for r in rows} != CARDS
        or value["notes"] != NOTES
    ):
        raise ValueError("Source SQL closed card membership differs")
    for row in rows:
        if (
            row["path"] != "rules/openfdd/" + row["id"][8:] + "/card.yaml"
            or row["queryPath"] != PATHS[row["id"]]
        ):
            raise ValueError("Source SQL ID/path pairing differs")
        pair(root, row)
    return {row["path"]: row for row in rows}


def before_sql_bytes(root, relative, current):
    """Unknown target mutations receive no normalization or historical exception."""
    relative = Path(relative).as_posix()
    if relative not in CARDS:
        return current
    row = inventory(root)[relative]
    before, after = pair(root, row)
    if current not in (before, after):
        raise ValueError("Unreviewed source SQL card change")
    return before


def preserves_card(root, relative, original_sha):
    if Path(relative).as_posix() not in CARDS:
        return False
    try:
        current = safe_file(root, relative)
        return sha(before_sql_bytes(root, relative, current)) == original_sha
    except (OSError, ValueError, KeyError, TypeError):
        return False


def card_phase(root):
    """Require all twelve complete cards to share one reviewed admission phase."""
    phases = set()
    for relative, row in inventory(root).items():
        before, after = pair(root, row)
        current = safe_file(root, relative)
        if current == before:
            phases.add("before")
        elif current == after:
            phases.add("proposed")
        else:
            raise ValueError("Unreviewed source SQL card change")
    if len(phases) != 1:
        raise ValueError("Partial source SQL card admission")
    return phases.pop()


def custody_paths(root):
    """Authenticate and enumerate the complete isolated metadata witness closure."""
    from scripts.source_sql_schema import image

    root = Path(root)
    inventory(root)
    for name in ("before", "proposed"):
        image(root, name)
    return (
        [root / PLAN / "proposal.json"]
        + [
            root / PLAN / lane / relative
            for relative in sorted(CARDS)
            for lane in ("before", "after")
        ]
        + [root / PLAN / ("schema-" + name + ".json.gz") for name in ("before", "proposed")]
        + [root / "scripts/source_sql_custody.py", root / "scripts/source_sql_schema.py"]
    )
