"""Bundle canonical cards in wheels without modifying the source checkout."""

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
