"""Validate generated Cargo metadata against authored inputs, not cached artifact claims."""

from pathlib import Path
import re
import tomllib

AUTOMATIC = {"autolib", "autobins", "autoexamples", "autotests", "autobenches"}
DEPENDENCIES = {"dependencies", "dev-dependencies", "build-dependencies"}


def normalized_metadata(repository: Path, package: Path, authored: dict, generated: dict) -> None:
    workspace = tomllib.loads((repository / "Cargo.toml").read_text())["workspace"]["package"]
    expected = {
        key: workspace[key] if isinstance(value, dict) and value.get("workspace") else value
        for key, value in authored["package"].items()
    }
    actual = generated["package"]
    for key, value in expected.items():
        if actual.get(key) != value:
            raise ValueError(f"Stale normalized Cargo package metadata: {key}")
    for key in actual.keys() - expected.keys():
        if key in AUTOMATIC and actual[key] is False:
            continue
        if key == "build" and actual[key] == (
            "build.rs" if (package / "build.rs").is_file() else False
        ):
            continue
        if key == "readme" and actual[key] is False and not (package / "README.md").exists():
            continue
        raise ValueError(f"Unexplained generated Cargo package field: {key}")
    for section in DEPENDENCIES:
        source = authored.get(section, {})
        target = generated.get(section, {})
        if source.keys() != target.keys():
            raise ValueError(f"Normalized Cargo dependency set differs: {section}")
        for name, value in source.items():
            value = {"version": value} if isinstance(value, str) else dict(value)
            value.pop("path", None)  # Cargo removes local paths for published dependencies.
            if not value.get("version") or target[name] != value:
                raise ValueError(f"Normalized Cargo dependency metadata differs: {name}")
    expected_targets: dict[str, object] = {}
    if (package / "src/lib.rs").is_file():
        expected_targets["lib"] = {
            "name": expected["name"].replace("-", "_"),
            "path": "src/lib.rs",
            **authored.get("lib", {}),
        }
    if (package / "src/main.rs").is_file():
        if "bin" in authored:
            expected_targets["bin"] = authored["bin"]
        else:
            expected_targets["bin"] = [{"name": expected["name"], "path": "src/main.rs"}]
    for section, value in expected_targets.items():
        if generated.get(section) != value:
            raise ValueError(f"Normalized Cargo target differs: {section}")
    known_sections = {"package"} | DEPENDENCIES | set(expected_targets)
    for section in generated.keys() | authored.keys():
        if section in known_sections:
            continue
        if section not in authored or generated.get(section) != authored[section]:
            raise ValueError(f"Unexplained normalized Cargo section: {section}")


def lock_metadata(repository: Path, actual: dict) -> None:
    expected = tomllib.loads((repository / "Cargo.lock").read_text())
    if actual["version"] != expected["version"]:
        raise ValueError("Cargo lock format differs")

    def keys(p):
        return p["name"], p["version"], p.get("source")

    known = {keys(p): p for p in expected["package"]}
    observed = {keys(p): p for p in actual["package"]}
    if len(observed) != len(actual["package"]):
        raise ValueError("Duplicate Cargo lock package")
    for key, package in observed.items():
        source = known.get(key)
        if source is None:
            raise ValueError(f"Unknown Cargo lock package: {key}")
        # A packaged crate may use fewer feature-dependent edges than the whole workspace.
        if not set(package.get("dependencies", [])).issubset(source.get("dependencies", [])):
            raise ValueError(f"Foreign Cargo dependency edge: {key}")
        if {k: v for k, v in package.items() if k != "dependencies"} != {
            k: v for k, v in source.items() if k != "dependencies"
        }:
            raise ValueError(f"Cargo package checksum/source metadata differs: {key}")
        for dependency in package.get("dependencies", []):
            parts = dependency.split(" ")
            if not any(
                p["name"] == parts[0] and (len(parts) < 2 or p["version"] == parts[1])
                for p in observed.values()
            ):
                raise ValueError(f"Unresolved Cargo lock dependency: {dependency}")


def validate_archive(repository: Path, package: Path, archive, members: dict) -> None:
    def read(name):
        if name not in members or not members[name].isfile():
            raise ValueError(f"Missing authoritative Cargo metadata: {name}")
        stream = archive.extractfile(members[name])
        if stream is None:
            raise ValueError(f"Unreadable Cargo metadata: {name}")
        return stream.read()

    authored = tomllib.loads((package / "Cargo.toml").read_text())
    if read("Cargo.toml.orig") != (package / "Cargo.toml").read_bytes():
        raise ValueError("Cargo authored manifest differs")
    normalized_metadata(repository, package, authored, tomllib.loads(read("Cargo.toml").decode()))
    lock_metadata(repository, tomllib.loads(read("Cargo.lock").decode()))
    if ".cargo_vcs_info.json" in members:
        import json

        vcs = json.loads(read(".cargo_vcs_info.json"))
        sha = vcs.get("git", {}).get("sha1", "")
        if (
            vcs.get("path_in_vcs") != package.relative_to(repository).as_posix()
            or re.fullmatch("[0-9a-f]{40}", sha) is None
            or type(vcs["git"].get("dirty", False)) is not bool
        ):
            raise ValueError("Invalid Cargo VCS provenance shape/path")
        # Historical commit is informational; full authored/generated bytes prove equivalence.
