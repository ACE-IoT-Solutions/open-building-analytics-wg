"""Audit KG1's current inputs without changing cards, vectors or live role bindings."""

import argparse
import json
from pathlib import Path

from scripts.kb.role_audit import audit, load_brick, render_deprecations, render_inventory

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--brick",
        type=Path,
        default=ROOT / "spec/ontologies/brick-1.5.0.ttl",
        help="full pinned Brick.ttl source",
    )
    parser.add_argument("--write", action="store_true", help="refresh the two docs/kb inventories")
    parser.add_argument("--check", action="store_true", help="check inventories without writing")
    args = parser.parse_args()
    if args.write and args.check:
        parser.error("choose either --write or --check")
    graph = load_brick(args.brick, ROOT / "spec/ontologies/lock.json")
    result = audit(ROOT, graph)
    if result["errors"]:
        print("\n".join(result["errors"]))
        return 1
    outputs = {
        "role-inventory.md": render_inventory(result),
        "brick-deprecations.md": render_deprecations(result),
    }
    for name, content in outputs.items():
        path = ROOT / "docs/kb" / name
        if args.write:
            path.write_text(content)
        elif args.check and (not path.exists() or path.read_text() != content):
            print(f"stale knowledge-base inventory: {path.relative_to(ROOT)}")
            return 1
    print(
        json.dumps(
            {key: value for key, value in result.items() if key not in {"roles", "deprecations"}},
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
