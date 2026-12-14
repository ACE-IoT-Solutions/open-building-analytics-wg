"""Publish one metadata catalog and task-discovery contract from current source evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.catalog_data import build_catalog, encoded  # noqa: E402 - direct-script repository bootstrap
from scripts.agent_assets import build_agent_assets  # noqa: E402 - direct-script repository bootstrap


def synchronize(root: Path = ROOT, check: bool = False):
    catalog, assets, site = build_catalog(root)
    jsonschema.validate(catalog, json.loads((root / "web/catalog.schema.json").read_text()))
    assets.update(build_agent_assets(root, catalog, site))
    public = root / "web/public"
    inventory = public / "catalog-assets.json"
    previous = json.loads(inventory.read_text()).get("assets", []) if inventory.exists() else []
    old_paths = {item["path"] for item in previous}
    if any(Path(name).is_absolute() or ".." in Path(name).parts for name in old_paths):
        raise ValueError("Invalid previous catalog asset path")
    assets["catalog-assets.json"] = encoded(
        {
            "generator": "scripts/build_catalog.py",
            "assets": [
                {"path": name, "sha256": hashlib.sha256(content).hexdigest()}
                for name, content in sorted(assets.items())
            ],
        }
    )
    stale = []
    for name, content in assets.items():
        target = public / name
        if check:
            if not target.is_file() or target.read_bytes() != content:
                stale.append(name)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    for name in old_paths - set(assets) - {"conformance.json"}:
        target = public / name
        if target.is_file():
            if check:
                stale.append(name)
            else:
                target.unlink()
    if stale:
        raise ValueError("Stale catalog assets: " + ", ".join(sorted(stale)))
    return catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    catalog = synchronize(check=args.check)
    print(
        f"Catalog: {len(catalog['rules'])} source cards, {len(catalog['families'])} actual families"
    )


if __name__ == "__main__":
    main()
