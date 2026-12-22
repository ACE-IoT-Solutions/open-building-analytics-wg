"""Content inputs for one native rule, independent of portal/build metadata.

Shared runtime directories are deliberately conservative dependencies. A shared
module change can invalidate several rules; another rule's card or vectors cannot.
"""

import hashlib
import json
from pathlib import Path

VERSION = "oba-rule-evidence-v1"
EXCLUDED = {"__pycache__", "target", "build", "dist", "node_modules", ".venv", "tests"}
SOURCE_SUFFIXES = {
    ".py",
    ".rs",
    ".sql",
    ".R",
    ".r",
    ".axon",
    ".fan",
    ".xeto",
    ".mo",
    ".json",
    ".jsonld",
    ".toml",
    ".lock",
    ".props",
    ".yaml",
    ".sh",
    ".yml",
}
DISPLAY = {
    "title",
    "summary",
    "whyItMatters",
    "likelyCauses",
    "falsePositiveNotes",
    "figures",
    "workedExample",
    "reviewers",
    "nextChecks",
    "licenceNote",
    "status",
}


def files(path: Path):
    if path.is_file():
        return {path}
    return {
        p
        for p in path.rglob("*")
        if p.is_file()
        and (p.suffix in SOURCE_SUFFIXES or p.name in {"Containerfile", "Dockerfile"})
        and not EXCLUDED.intersection(p.relative_to(path).parts)
    }


def card_input(card, language, profile=None):
    """Other implementations' capability/display edits are not execution inputs."""
    result = {k: v for k, v in card.items() if k not in DISPLAY | {"implementations"}}
    implementation = card.get("implementations", {}).get(language, {})
    result["implementation"] = {
        k: v for k, v in implementation.items() if k not in {"notes", "reason", "profiles"}
    }
    if profile is not None:
        result["profile"] = implementation.get("profiles", {}).get(profile)
    return result


def runtime_paths(root, card, language, profile=None):
    """Explicit native boundaries; leaf kernels exclude sibling kernel files.

    Family modules and harnesses remain shared. R/Axon rely on package-wide
    function lookup, so their runtime source sets remain conservative.
    """
    package = root / "packages" / language
    implementation = card.get("implementations", {}).get(language, {})
    record = implementation.get("profiles", {}).get(profile, {}) if profile else implementation
    path = root / (record.get("path") or implementation.get("path") or "__missing__")
    paths = {path}
    if language == "python":
        source = package / "src/open_building_analytics"
        paths.update(source.glob("*.py"))
        paths.update(files(source / "core"))
        if (
            path.is_relative_to(source)
            and path.parent != source
            and "rules" not in path.relative_to(source).parts
        ):
            paths.update(files(path.parent))
        paths.update({root / "pyproject.toml", root / "uv.lock", package / "pyproject.toml"})
        paths.update(package.glob("*.py"))
        for name in ("openfdd_profile", "source_screening"):
            if any(k in card.get("pipeline", {}) for k in ("profile", "apar", "sourceScreening")):
                paths.update(files(source / name))
    elif language == "rust":
        source = package / "crates/oba-rules/src"
        paths.update(source.glob("*.rs"))
        for name in ("core", "stages", "independent", "json_transport"):
            paths.update(files(source / name))
        if (
            path.is_relative_to(source)
            and path.parent != source
            and "rules" not in path.relative_to(source).parts
        ):
            paths.update(files(path.parent))
        for name in ("openfdd_profile", "source_screening"):
            if any(k in card.get("pipeline", {}) for k in ("profile", "apar", "sourceScreening")):
                paths.update(files(source / name))
        paths.update(files(package / "crates/oba-cli/src"))
        paths.update(package.glob("crates/*/Cargo.toml"))
        paths.update(package.glob("crates/*/build.rs"))
        paths.update({root / "Cargo.toml", root / "Cargo.lock"})
    elif language == "sql":
        for name in (
            "harness",
            "lib",
            "stages",
            "source_clock",
            "source_numeric",
            "source_transport",
            "source_batch",
        ):
            paths.update(files(package / name))
        paths.update(package.glob("*.py"))
        paths.update(package.glob("*.toml"))
        paths.update({root / "pyproject.toml", root / "uv.lock"})
        if path.is_relative_to(package) and path.relative_to(package).parts[0] != "rules":
            family = package / path.relative_to(package).parts[0]
            paths.update(p for p in files(family) if "rules" not in p.relative_to(family).parts)
    elif language == "r":
        for name in ("R", "inst", "conformance", "container", "tools"):
            paths.update(files(package / name))
        paths = {
            p
            for p in paths
            if not p.is_relative_to(package / "inst/cards")
            and p != package / "inst/source-manifest.json"
        }
        paths.update({package / "DESCRIPTION", package / "NAMESPACE"})
    elif language == "axon":
        for name in ("src", "native", "harness", "fantom", "container"):
            paths.update(files(package / name))
        paths.add(package / "runner.py")
        paths.update(package.glob("*.props"))
    elif language == "cdl":
        for name in ("generator", "src", "modelica"):
            paths.update(files(package / name))
        paths.update(package.glob("*.py"))
        paths.update({package / "Cargo.toml", package / "Cargo.lock"})
    else:
        raise ValueError(f"Unknown evidence language: {language}")
    return paths


def digest_inputs(root, paths, *, language, profile=None, cards=()):
    """Hash paths and bytes, representing absence explicitly (never silently dropping it)."""
    digest = hashlib.sha256((VERSION + "\0" + language + "\0" + str(profile)).encode())
    for path in sorted(set(paths)):
        relative = path.relative_to(root).as_posix()
        digest.update(relative.encode() + b"\0")
        if not path.exists():
            digest.update(b"missing\0")
            continue
        if not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Evidence input is not an owned file: {relative}")
        if path.name == "card.yaml" or (
            language == "r" and relative.startswith("packages/r/inst/cards/")
        ):
            value = card_input(json.loads(path.read_bytes()), language, profile)
        elif relative == "spec/evaluation-profiles/registry.json" and profile:
            value = json.loads(path.read_bytes())["profiles"].get(profile)
        elif relative == "spec/roles/oba-roles.json":

            def card_roles(card):
                roles = card.get("roles", [])
                if isinstance(roles, dict):
                    return [role for group in roles.values() for role in group]
                return roles

            names = {
                r if isinstance(r, str) else r["name"] for card in cards for r in card_roles(card)
            }
            value = [r for r in json.loads(path.read_bytes())["roles"] if r["name"] in names]
        else:
            digest.update(b"bytes\0" + path.read_bytes() + b"\0")
            continue
        digest.update(b"json\0" + json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
        digest.update(b"\0")
    return digest.hexdigest()


def rule_paths(root, card_path, language, profile=None):
    card = json.loads(card_path.read_bytes())
    paths = {
        card_path,
        root / "conformance/results.schema.json",
    }
    paths.update(runtime_paths(root, card, language, profile))
    if language == "rust":
        paths.add(root / "packages/rust/crates/oba-rules/bundle" / card_path.relative_to(root))
    paths.add(root / "conformance/case_inventory.py")
    for folder in ("vectors", "native-vectors"):
        paths.update(p for p in (card_path.parent / folder).rglob("*") if p.is_file())
    for name in (
        "semantics.md",
        "logic.md",
        "units.md",
        "vectors.md",
        "operating-state.md",
        "staged-operands.md",
        "logic.schema.json",
        "vector-case.schema.json",
        "vector-expected.schema.json",
        "roles/oba-roles.json",
    ):
        paths.add(root / "spec" / name)
    # Schemas and hand/source authorities used by native batch pipelines.
    domains = {
        "aircx": "aircx",
        "apar": "apar",
        "vpacc": "vpacc",
        "resetTrim": "reset_trim",
        "scheduleRuntime": "schedule_runtime",
        "economizerScreening": "economizer",
        "sourceScreening": "source_screening",
        "profile": "source_screening",
        "unitary": "unitary_fcu",
    }
    for key, domain in domains.items():
        if key not in card.get("pipeline", {}):
            continue
        paths.update((root / "conformance").glob(domain + "*.py"))
        paths.update((root / "conformance").glob(domain + "*.json"))
        paths.update((root / "spec").glob(domain.replace("_", "-") + "*.json"))
        paths.update(files(root / "spec" / domain.replace("_", "-")))
        for parent in ("docs/evidence", "spec/profiles", "conformance/_generated"):
            for directory in (root / parent).glob(domain.replace("_", "-") + "*"):
                paths.update(files(directory))
    return paths


def rule_digest(root, card_path, language, profile=None):
    card = json.loads(card_path.read_bytes())
    return digest_inputs(
        root,
        rule_paths(root, card_path, language, profile),
        language=language,
        profile=profile,
        cards=[card],
    )
