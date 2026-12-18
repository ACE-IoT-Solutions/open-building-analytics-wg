"""Bundle complete named profile resources without modifying the source checkout."""

import hashlib
import json
from tempfile import TemporaryDirectory
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface

PROFILES = {
    "condenser_water": (
        "bundled-condenser-water",
        "cw-apr-1",
        "c3f5ce7c1bfb777da6b827af810cb35abbb01646890b6f2615f02ac8c52c4330",
    ),
    "minimum_oa": (
        "bundled-minimum-oa",
        "oa-1",
        "51e1f8acd143cd7ab28ca70c1865225ce89be05a57493dbc15328691077a752e",
    ),
    "chilled_water": (
        "bundled-chilled-water",
        "chw-1",
        "aa13ed16f30428876a5c1e34401244f9c4e0080191f5cddcd3a47436f743bc85",
    ),
}


def owned_resource_root(package, repository, source_layout, bundled, source):
    """Prefer artifact closure; only the exact canonical source layout may fall back."""
    own = package / bundled
    if own.is_symlink() or (own.exists() and not own.is_dir()):
        raise RuntimeError(f"Invalid artifact-owned resource closure: {bundled}")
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
                raise RuntimeError("Python LICENSE differs from canonical root MIT license")
        rules = owned_resource_root(package, repository, source_layout, "bundled-cards", "rules")
        cards = sorted(rules.rglob("card.yaml"))
        if not cards:
            raise RuntimeError("cannot build a rule package without canonical cards")
        includes = build_data.setdefault("force_include", {})
        self._oa_resource_stage = TemporaryDirectory(prefix="oba-profile-package-")
        for card in cards:
            relative = card.relative_to(rules)
            destination = (
                f"bundled-cards/{relative}"
                if self.target_name == "sdist"
                else f"open_building_analytics/data/{relative}"
            )
            includes[str(card)] = destination
        self.bundle_utility_si(package, repository, source_layout, includes)
        for module, (bundled, slug, pinned) in PROFILES.items():
            self.bundle_profile(
                package, repository, source_layout, rules, includes, module, bundled, slug, pinned
            )

    def bundle_profile(
        self, package, repository, source_layout, rules, includes, module, bundled, slug, pinned
    ):
        native_source = package / "src/open_building_analytics" / module / "source/_generated"
        contract_body = (native_source / "contract.json").read_bytes()
        if hashlib.sha256(contract_body).hexdigest() != pinned:
            raise RuntimeError(f"{module} package contract snapshot drift")
        contract = json.loads(contract_body)
        index_body = (native_source / "authority-index.json").read_bytes()
        if hashlib.sha256(index_body).hexdigest() != contract["authorityIndexSha256"]:
            raise RuntimeError(f"{module} authority index snapshot drift")
        refs = {item["path"]: item["sha256"] for item in json.loads(index_body)["files"]}
        for name in contract["mutableQualificationFiles"]:
            refs[name] = None
        resources = owned_resource_root(package, repository, source_layout, bundled, ".")
        for relative in contract.get("cardPaths", [f"rules/openfdd/{slug}/card.yaml"]):
            if not relative.startswith("rules/"):
                raise RuntimeError(f"Unsafe {module} physical card reference")
            if (rules / relative.removeprefix("rules/")).read_bytes() != (
                resources / relative
            ).read_bytes():
                raise RuntimeError(f"{module} physical card and own resource closure differ")
        historical = {ref["path"] for ref in contract.get("historicalAuthoringRefs", [])}
        historical.update(ref["path"] for ref in contract.get("historicalTestRefs", []))
        if "historicalAuthoringSchemaRef" in contract:
            historical.add(contract["historicalAuthoringSchemaRef"]["path"])
        tooling_refs = contract.get("currentSourceToolingRefs", [])
        if tooling_refs:
            tooling = owned_resource_root(
                package, repository, source_layout, bundled + "-source-tooling", "."
            )
            for ref in tooling_refs:
                relative = Path(ref["path"])
                if relative.is_absolute() or ".." in relative.parts:
                    raise RuntimeError("Unsafe source-tooling path")
                target = tooling.resolve()
                for part in relative.parts:
                    target = target / part
                    if target.is_symlink():
                        raise RuntimeError("Source tooling must not borrow a symlink")
                body = target.read_bytes()
                if hashlib.sha256(body).hexdigest() != ref["sha256"]:
                    raise RuntimeError("Source-tooling guard differs")
                if self.target_name == "sdist":
                    stage = (
                        Path(self._oa_resource_stage.name) / module / "source-tooling" / relative
                    )
                    stage.parent.mkdir(parents=True, exist_ok=True)
                    stage.write_bytes(body)
                    includes[str(stage)] = f"{bundled}-source-tooling/{relative}"
        for name, expected in sorted(refs.items()):
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts:
                raise RuntimeError(f"Unsafe {module} package resource path")
            if name in historical:
                target = resources.resolve()
                for part in relative.parts:
                    target = target / part
                    if target.is_symlink():
                        raise RuntimeError("Historical profile witness must not borrow a symlink")
            body = (resources / relative).read_bytes()
            if expected is not None and hashlib.sha256(body).hexdigest() != expected:
                raise RuntimeError(f"Stale {module} authority resource: {name}")
            destination = (
                f"{bundled}/{name}"
                if self.target_name == "sdist"
                else f"open_building_analytics/{module}/bundle/{name}"
            )
            # ALL inputs are staged; automatic importable src selection stays intact.
            # Family prefix prevents shared helper paths colliding across closures.
            include_source = Path(self._oa_resource_stage.name) / module / relative
            include_source.parent.mkdir(parents=True, exist_ok=True)
            include_source.write_bytes(body)
            includes[str(include_source)] = destination

    def bundle_utility_si(self, package, repository, source_layout, includes):
        # Data-only source assembly; no import of the SDK or scientific kernels.
        import runpy

        builder = package / "src/open_building_analytics/utility_si/build_resources.py"
        assemble = runpy.run_path(str(builder))["assemble"]
        files = assemble(package, repository, source_layout)
        for relative, raw in files.items():
            staged = Path(self._oa_resource_stage.name) / "utility-si" / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(raw)
            prefix = (
                "src/open_building_analytics/utility_si/"
                if self.target_name == "sdist"
                else "open_building_analytics/utility_si/"
            )
            includes[str(staged)] = prefix + relative

    def finalize(self, version: str, build_data: dict, artifact_path: str) -> None:
        self._oa_resource_stage.cleanup()
