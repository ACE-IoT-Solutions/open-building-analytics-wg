"""Proposed hatch helper; resource copy only, no native import or metadata activation."""

import hashlib
import json
from pathlib import Path


def bundle_zone_comfort(package, includes, target_name):
    module = package / "src/open_building_analytics/zone_comfort"
    assembly = json.loads((module / "source/_generated/assembly.json").read_bytes())
    if module.is_symlink() or module.parent.is_symlink():
        raise RuntimeError("Aliased zone source package/module anchor")
    bundle = module / "bundle"
    if bundle.is_symlink() or not bundle.is_dir():
        raise RuntimeError("Missing own zone-comfort bundle")
    seen = set()
    for item in assembly["resources"]:
        relative = Path(item["path"])
        if relative.is_absolute() or ".." in relative.parts or item["path"] in seen:
            raise RuntimeError("Invalid zone resource membership")
        seen.add(item["path"])
        source = bundle / relative
        current = bundle
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                raise RuntimeError("Borrowed zone resource symlink")
        if hashlib.sha256(source.read_bytes()).hexdigest() != item["sha256"]:
            raise RuntimeError("Zone resource byte drift")
        prefix = "src/" if target_name == "sdist" else ""
        includes[str(source)] = (
            prefix + "open_building_analytics/zone_comfort/bundle/" + relative.as_posix()
        )
    for card in assembly["physicalCards"]:
        origin = bundle / card["path"]
        suffix = card["path"].removeprefix("rules/")
        destination = (
            "bundled-cards/" if target_name == "sdist" else "open_building_analytics/data/"
        ) + suffix
        duplicates = [name for name, dest in includes.items() if dest == destination]
        if duplicates:
            if any(Path(name).read_bytes() != origin.read_bytes() for name in duplicates):
                raise RuntimeError("Conflicting physical zone card destinations")
        else:
            includes[str(origin)] = destination

    # Explicit closed source metadata/module membership; compiled caches are not artifact source.
    for name in assembly["moduleMembership"]:
        relative = Path(name)
        if (
            relative.is_absolute()
            or ".." in relative.parts
            or "__pycache__" in relative.parts
            or relative.suffix in (".pyc", ".pyo")
        ):
            raise RuntimeError("Invalid zone module membership")
        source = module / relative
        current = module
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                raise RuntimeError("Borrowed zone module component")
        if not source.is_file():
            raise RuntimeError("Missing zone module member")
        prefix = "src/" if target_name == "sdist" else ""
        includes[str(source)] = (
            prefix + "open_building_analytics/zone_comfort/" + relative.as_posix()
        )
