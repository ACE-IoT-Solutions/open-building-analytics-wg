"""Generate the authored-card index without confusing roadmap targets with delivered rules."""

import argparse
import json
from pathlib import Path
import re
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "rules/index.yaml"
INVENTORY = ROOT / "docs/plans/rule-inventory.md"


def targets() -> list[dict[str, Any]]:
    """Read the explicitly planned counts in the inventory's first family table."""
    heading = INVENTORY.read_text().split("Total planned:", 1)[0]
    result = []
    for line in heading.splitlines():
        match = re.match(r"\| `([^`]+)` \| ([^|]+) \| ([^|]+) \|", line)
        if not match:
            continue
        family, count, milestone = (value.strip() for value in match.groups())
        result.append(
            {
                "family": family,
                "plannedCount": int(count) if count.isdigit() else None,
                "planningNote": count,
                "milestone": milestone,
            }
        )
    if not result:
        raise ValueError("No planned families found in inventory")
    return result


def vector_count(directory: Path) -> int:
    """Count canonical CSV cases and structured requests once per vector folder."""
    return len(
        {p.parent for name in ("case.json", "request.json") for p in directory.glob("*/" + name)}
    )


def build() -> dict[str, Any]:
    planned = targets()
    families = {row["family"] for row in planned}
    cards = []
    for path in sorted((ROOT / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        if card["family"] not in families:
            raise ValueError(f"Unplanned family {card['family']}: add an inventory entry first")
        if not card["id"].startswith(card["family"] + "."):
            raise ValueError(f"Rule id does not use its family prefix: {card['id']}")
        cards.append(
            {
                "id": card["id"],
                "family": card["family"],
                "title": card["title"],
                "revision": card["revision"],
                "status": card["status"],
                "path": path.relative_to(ROOT).as_posix(),
                "vectorCount": vector_count(path.parent / "vectors"),
            }
        )
    if len({row["id"] for row in cards}) != len(cards):
        raise ValueError("Duplicate authored card ids")
    for row in planned:
        row["authoredCount"] = sum(card["family"] == row["family"] for card in cards)
        row["remainingPlanned"] = (
            max(0, row["plannedCount"] - row["authoredCount"])
            if row["plannedCount"] is not None
            else None
        )
        row["reviewedCount"] = sum(
            card["family"] == row["family"] and card["status"] in ("reviewed", "verified")
            for card in cards
        )
    return {
        "generated": True,
        "source": "docs/plans/rule-inventory.md and rules/**/card.yaml",
        "note": "Authored cards are distinct from source drafts, reviewed content and language conformance.",
        "families": planned,
        "rules": cards,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--require-family",
        action="append",
        default=[],
        help="Explicit milestone gate: require this family's full numeric planned count",
    )
    args = parser.parse_args()
    index = build()
    for family in args.require_family:
        row = next((row for row in index["families"] if row["family"] == family), None)
        if row is None or row["plannedCount"] is None:
            raise SystemExit(f"No fixed numeric target for {family}")
        if row["authoredCount"] != row["plannedCount"]:
            raise SystemExit(
                f"{family}: {row['authoredCount']}/{row['plannedCount']} authored cards; milestone incomplete"
            )
    # One generated rule per line keeps a growing catalog reviewable below500lines.
    fields = [
        "  " + json.dumps(key) + ": " + json.dumps(value, ensure_ascii=False)
        for key, value in index.items()
        if key != "rules"
    ]
    rows = ["    " + json.dumps(row, ensure_ascii=False) for row in index["rules"]]
    content = "{\n" + ",\n".join(fields) + ',\n  "rules": [\n' + ",\n".join(rows) + "\n  ]\n}\n"
    if args.check:
        if not TARGET.exists() or TARGET.read_text() != content:
            raise SystemExit("Stale rule index: run scripts/build_rule_index.py")
    else:
        TARGET.write_text(content)
    print(
        f"Rule index: {len(index['rules'])} authored cards; future family targets remain explicit"
    )


if __name__ == "__main__":
    main()
