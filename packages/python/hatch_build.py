"""Bundle canonical cards in wheels without modifying the source checkout."""

import hashlib
import json
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class CustomBuildHook(BuildHookInterface):
    def initialize(self, version: str, build_data: dict) -> None:
        package = Path(self.root)
        repository = package.parents[1]
        if (repository / "spec/VERSION").exists():
            if (package / "LICENSE").read_bytes() != (repository / "LICENSE").read_bytes():
                raise RuntimeError("Python LICENSE differs from the canonical root MIT license")
        rules = repository / "rules"
        if not rules.exists():
            # Source distributions include the same cards under bundled-cards.
            rules = package / "bundled-cards"
        cards = sorted(rules.rglob("card.yaml"))
        if not cards:
            raise RuntimeError("cannot build a rule package without canonical cards")
        includes = build_data.setdefault("force_include", {})
        for card in cards:
            relative = card.relative_to(rules)
            destination = (
                f"bundled-cards/{relative}"
                if self.target_name == "sdist"
                else f"open_building_analytics/data/{relative}"
            )
            includes[str(card)] = destination

        # Copy the complete named OA closure; never import a native evaluator here.
        native_source = package / "src/open_building_analytics/minimum_oa/source/_generated"
        contract_body = (native_source / "contract.json").read_bytes()
        if (
            hashlib.sha256(contract_body).hexdigest()
            != "b27ed9cd538549b8ea0bd919a7dcf8b11e02327e159467fd884494b06ec3982a"
        ):
            raise RuntimeError("OA package contract snapshot drift")
        contract = json.loads(contract_body)
        index_body = (native_source / "authority-index.json").read_bytes()
        if hashlib.sha256(index_body).hexdigest() != contract["authorityIndexSha256"]:
            raise RuntimeError("OA authority index snapshot drift")
        refs = {item["path"]: item["sha256"] for item in json.loads(index_body)["files"]}
        for name in contract["mutableQualificationFiles"]:
            refs[name] = None
        resources = (
            repository
            if (repository / "spec/VERSION").is_file()
            else package / "bundled-minimum-oa"
        )
        for name, expected in sorted(refs.items()):
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts:
                raise RuntimeError("Unsafe OA package resource path")
            source = resources / relative
            body = source.read_bytes()
            if expected is not None and hashlib.sha256(body).hexdigest() != expected:
                raise RuntimeError(f"Stale OA authority resource: {name}")
            destination = (
                f"bundled-minimum-oa/{name}"
                if self.target_name == "sdist"
                else f"open_building_analytics/minimum_oa/bundle/{name}"
            )
            includes[str(source)] = destination
