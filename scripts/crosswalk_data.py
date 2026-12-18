"""Resolve crosswalk links from actual cards without inferring rule equivalence."""

import json
from pathlib import Path

from scripts.ocl_crosswalk import load_references, resolve_references


def resolve_crosswalk(root: Path, cards: list[dict]) -> list[dict]:
    path = root / "rules/crosswalk.yaml"
    if not path.exists():
        return []
    rows = json.loads(path.read_text())
    ocl = load_references(root) if any(row.get("openControlLibrary") for row in rows) else {}
    catalog = {card["id"]: card for card in cards}
    if len(catalog) != len(cards):
        raise ValueError("Duplicate catalog card in crosswalk resolution")
    for idea in rows:
        idea["openControlLibrary"] = resolve_references(idea, ocl)
        unknown = set(idea["cards"]) - catalog.keys()
        if unknown:
            raise ValueError(f"Crosswalk references unknown catalog cards: {sorted(unknown)}")
        idea["cardDetails"] = [
            {key: catalog[identifier][key] for key in ("id", "title", "status")}
            for identifier in idea["cards"]
        ]
        for variant in idea["externalVariants"]:
            card = catalog.get(variant["id"])
            # Card presence and editorial review are independent of implementation status.
            variant["cardAvailable"] = card is not None
            variant["cardTitle"] = card["title"] if card is not None else None
            variant["cardStatus"] = card["status"] if card is not None else None
    return rows
