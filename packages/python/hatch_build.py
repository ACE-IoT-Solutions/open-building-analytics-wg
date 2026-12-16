"""Bundle canonical cards in wheels without modifying the source checkout."""

import hashlib
import json
from tempfile import TemporaryDirectory
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


def owned_resource_root(package, repository, source_layout, bundled, source):
    """Prefer the artifact's own closure; only the canonical source layout may fall back."""
    own = package / bundled
    if own.is_dir():
        return own
    if source_layout:
        return repository / source
    raise RuntimeError(f"Missing artifact-owned resource closure: {bundled}")


class CustomBuildHook(BuildHookInterface):
    def initialize(self, version: str, build_data: dict) -> None:
        package = Path(self.root)
        repository = package.parents[1]
        source_layout = package.resolve() == repository.resolve() / "packages/python"
        source_layout = source_layout and (repository / "spec/VERSION").is_file()
        if source_layout:
            if (package / "LICENSE").read_bytes() != (repository / "LICENSE").read_bytes():
                raise RuntimeError("Python LICENSE differs from the canonical root MIT license")
        # An extracted sdist owns these files even if extracted inside a checkout.
        # A missing/partial closure never borrows mutable metadata from an ancestor.
        rules = owned_resource_root(package, repository, source_layout, "bundled-cards", "rules")
        cards = sorted(rules.rglob("card.yaml"))
        if not cards:
            raise RuntimeError("cannot build a rule package without canonical cards")
        includes = build_data.setdefault("force_include", {})
        # One source pathname cannot be force-included at two destinations.
        # Retain hook-owned byte copies only for collisions, through artifact completion.
        self._oa_resource_stage = TemporaryDirectory(prefix="oba-oa1-package-")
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
        resources = owned_resource_root(
            package, repository, source_layout, "bundled-minimum-oa", "."
        )
        if (rules / "openfdd/oa-1/card.yaml").read_bytes() != (
            resources / "rules/openfdd/oa-1/card.yaml"
        ).read_bytes():
            raise RuntimeError("OA physical card and own resource closure differ")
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
            include_source = source
            if str(source) in includes and includes[str(source)] != destination:
                include_source = Path(self._oa_resource_stage.name) / relative
                include_source.parent.mkdir(parents=True, exist_ok=True)
                include_source.write_bytes(body)
            includes[str(include_source)] = destination

    def finalize(self, version: str, build_data: dict, artifact_path: str) -> None:
        self._oa_resource_stage.cleanup()
