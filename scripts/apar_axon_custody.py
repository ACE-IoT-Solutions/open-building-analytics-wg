"""Exact Axon28 metadata overlay, composed before the existing R28 projection."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

PLAN = Path("docs/evidence/apar-axon-production-admission-plan-20261217/_generated")
INDEX = PLAN / "cards-plan.json"
INDEX_SHA = "3282a9aaf727fc2cba54b07e47859be58cde6a8b8169d7c83137ff9bcfc0287c"
CARDS = {f"rules/apar/r{i:02}/card.yaml" for i in range(1, 29)}
PATH = "packages/axon/native/apar/api.axon"
NOTES = (
    "Handwritten native Axon APAR batch kernel with explicit AHU/context binding and full "
    "batch diagnostics; current corpus-bound matrix determines verification. "
    "No streaming or field-validation claim."
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def capability_block(record):
    return (
        '    "axon": '
        + json.dumps(record, indent=2, ensure_ascii=True, allow_nan=False).replace("\n", "\n    ")
    ).encode()


def promoted_bytes(before):
    document = json.loads(before)
    old = document["implementations"]["axon"]
    if old["status"] != "not_implemented" or old["path"] is not None:
        raise ValueError("APAR Axon preimage is not unavailable")
    new = deepcopy(old)
    new.update(status="implemented", path=PATH, notes=NOTES)
    old_block = capability_block(old)
    if before.count(old_block) != 1:
        raise ValueError("APAR Axon capability block is not unique")
    result = before.replace(old_block, capability_block(new), 1)
    document["implementations"]["axon"] = new
    if json.loads(result) != document:
        raise ValueError("APAR Axon overlay changed another card field")
    return result


def inventory(root):
    body = (root / INDEX).read_bytes()
    if sha(body) != INDEX_SHA:
        raise ValueError("APAR Axon custody inventory differs")
    document = json.loads(body)
    rows = document["cards"]
    if (
        len(rows) != 28
        or {row["path"] for row in rows} != CARDS
        or document["notesProposal"] != NOTES
    ):
        raise ValueError("APAR Axon custody membership differs")
    result = {}
    for row in rows:
        relative = row["path"]
        if row["id"] != "apar." + Path(relative).parent.name:
            raise ValueError("APAR Axon custody identity differs")
        before = (root / PLAN / "root-preimages" / relative).read_bytes()
        after = (root / PLAN / "proposed-production-postimages" / relative).read_bytes()
        if (
            sha(before) != row["before"]
            or sha(after) != row["proposedProductionPostimage"]
            or after != promoted_bytes(before)
        ):
            raise ValueError("APAR Axon whole-card custody differs")
        result[relative] = row
    return result


def before_axon_bytes(root, relative, current):
    """Return an authenticated Root preimage; older R states remain R's obligation."""
    if relative not in CARDS or not (root / INDEX).exists():
        return current
    from scripts.apar_sql_custody import before_sql_bytes

    current = before_sql_bytes(root, relative, current)
    record = inventory(root)[relative]
    before = (root / PLAN / "root-preimages" / relative).read_bytes()
    if current == before:
        return current
    if sha(current) == record["proposedProductionPostimage"] and current == promoted_bytes(before):
        return before
    # Historical R28 fixtures predate this overlay. Their own exact byte guard
    # still has to accept the remaining card; this return alone grants no credit.
    target = json.loads(current)["implementations"]["axon"]
    if target["status"] == "not_implemented" and target["path"] is None:
        return current
    raise ValueError("Unreviewed APAR Axon card change: " + relative)


def preserves_card(root, relative, original_sha):
    if relative not in CARDS:
        return False
    try:
        record = inventory(root)[relative]
        before = (root / PLAN / "root-preimages" / relative).read_bytes()
        current = (root / relative).read_bytes()
        return (
            original_sha == record["before"]
            and sha(before) == original_sha
            and before_axon_bytes(root, relative, current) == before
        )
    except (OSError, ValueError, KeyError, TypeError):
        return False


def custody_paths(root):
    rows = inventory(root)
    paths = [root / INDEX] + [
        root / PLAN / lane / relative
        for relative in sorted(rows)
        for lane in ("root-preimages", "proposed-production-postimages")
    ]
    from scripts.apar_sql_custody import INDEX as SQL_INDEX, custody_paths as sql_paths

    if (root / SQL_INDEX).is_file():
        paths.extend(sql_paths(root))
    return paths
