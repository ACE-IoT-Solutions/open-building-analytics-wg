"""Validate KG1 drafts and generate their separate Brick extension offline."""

import argparse
import json
from pathlib import Path

from scripts.kb.brick_extension import compile_extension, read_typed, render_extension
from scripts.kb.role_audit import load_brick
from scripts.kb.role_map import migration_errors, read_mapping, validate_map
from scripts.kb.mapping_review import render_coverage

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--require-reviewed", action="store_true", help="enforce the KG1R gate")
    args = parser.parse_args()
    brick = load_brick(ROOT / "spec/ontologies/brick-1.5.0.ttl", ROOT / "spec/ontologies/lock.json")
    extension = read_typed(ROOT, "brick-extensions.yaml", "brick-extensions.schema.json")
    mapping = read_mapping(ROOT)
    if mapping["namespace"] != extension["namespace"]:
        raise ValueError("role map and Brick extension namespaces differ")
    graph = compile_extension(extension, brick)
    result = validate_map(ROOT, mapping, brick + graph)
    # Never write generated output after validation fails.
    errors = migration_errors(result) if args.require_reviewed else result["errors"]
    if errors:
        print("\n".join(errors))
        return 1
    outputs = {
        ROOT / "spec/ontology/oawg-brick-ext.ttl": render_extension(graph),
        ROOT / "docs/kb/mapping-coverage.md": render_coverage(ROOT, mapping),
    }
    for path, content in outputs.items():
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        elif args.check and (not path.exists() or path.read_text() != content):
            print(
                f"stale {path.relative_to(ROOT)}: run python -m scripts.validate_kb_roles --write"
            )
            return 1
    summary = {key: value for key, value in result.items() if key != "unmappedRoles"}
    for key in ("classProposedRoles", "sourceDefinedSignalRoles"):
        summary[key + "Count"] = len(summary.pop(key))
    summary["unmappedRoleCount"] = len(result["unmappedRoles"])
    summary["extensionClasses"] = len(extension["classes"])
    summary["entityProperties"] = len(extension.get("entityProperties", []))
    summary["equipmentClasses"] = len(extension.get("equipmentClasses", []))
    summary["migrationReady"] = not migration_errors(result)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
