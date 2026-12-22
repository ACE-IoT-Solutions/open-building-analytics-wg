"""Select scientific jobs from rule dependency inputs, never from portal edits alone."""

import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import TypedDict

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from conformance.evidence_inputs import card_input, rule_paths  # noqa: E402

LANGUAGES = ("python", "rust", "sql", "r", "axon", "cdl")


class ChangePlan(TypedDict):
    jobs: dict[str, bool]
    rules: dict[str, list[str]]
    profiles: dict[str, list[str]]
    validationRules: list[str]
    changed: list[str]
    reasons: dict[str, list[str]]
    full: bool
    base: str


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def base_ref(root, event):
    """Compare a PR against its merge base and a push against its actual predecessor."""
    if "pull_request" in event:
        return (
            git(root, "merge-base", event["pull_request"]["base"]["sha"], "HEAD").decode().strip()
        )
    before = event.get("before", "")
    if before and set(before) != {"0"}:
        return before
    # Manual incremental checks compare the latest commit. Full audits are explicit.
    return git(root, "rev-parse", "HEAD^").decode().strip()


def changed_paths(root, base):
    return {
        p.decode()
        for p in git(root, "diff", "--name-only", "--no-renames", "-z", base, "HEAD").split(b"\0")
        if p
    }


def roles(card):
    groups = card.get("roles", [])
    if isinstance(groups, dict):
        groups = [role for group in groups.values() for role in group]
    return {role if isinstance(role, str) else role["name"] for role in groups}


def plan(root, base, *, full=False) -> ChangePlan:
    changed = changed_paths(root, base)
    selected = {language: set() for language in LANGUAGES}
    profiles = {language: set() for language in LANGUAGES}
    package_checks = {
        language: any(
            p.startswith(f"packages/{language}/")
            and (
                Path(p).suffix
                in {
                    ".py",
                    ".rs",
                    ".sql",
                    ".R",
                    ".r",
                    ".json",
                    ".toml",
                    ".lock",
                    ".sh",
                    ".fan",
                    ".axon",
                    ".xeto",
                    ".mo",
                    ".cxf",
                }
                or Path(p).name in {"DESCRIPTION", "NAMESPACE", "Containerfile", "Dockerfile"}
            )
            for p in changed
        )
        for language in LANGUAGES
    }
    # Portal files are outside the scientific dependency closure; avoid even walking it.
    portal_only = bool(changed) and all(p.startswith("web/") for p in changed)
    cards = [] if portal_only and not full else sorted((root / "rules").glob("*/*/card.yaml"))
    reasons = {}

    @lru_cache(maxsize=None)
    def previous(path):
        try:
            return git(root, "show", f"{base}:{path}")
        except subprocess.CalledProcessError:
            return None

    def hits_for(path, card, language, profile=None):
        relative = path.relative_to(root).as_posix()
        inputs = {p.relative_to(root).as_posix() for p in rule_paths(root, path, language, profile)}
        hits = inputs & changed
        prior_card = previous(relative) if relative in hits else None
        if prior_card is not None:
            if card_input(json.loads(prior_card), language, profile) == card_input(
                card, language, profile
            ):
                hits.remove(relative)
        registry = "spec/roles/oba-roles.json"
        prior_registry = previous(registry) if registry in hits else None
        if prior_registry is not None:
            used = roles(card)
            old = [r for r in json.loads(prior_registry)["roles"] if r["name"] in used]
            new = [
                r for r in json.loads((root / registry).read_bytes())["roles"] if r["name"] in used
            ]
            if old == new:
                hits.remove(registry)
        hits |= {
            p
            for p in changed
            if not (root / p).exists()
            and p.startswith(f"packages/{language}/")
            and "/tests/" not in p
            and p not in inputs
        }
        if "Makefile" in changed:
            hits.add("Makefile")
        if profile:
            hits |= {
                p
                for p in changed
                if p.startswith(
                    (
                        "spec/profiles/",
                        "spec/evaluation-profiles/",
                        "conformance/profile",
                        "docs/evidence/",
                    )
                )
            }
        return hits

    for path in cards:
        card = json.loads(path.read_bytes())
        for language in LANGUAGES:
            impl = card["implementations"][language]
            records = [(None, impl), *impl.get("profiles", {}).items()]
            for profile, record in records:
                if record["status"] == "not_implemented" or (
                    language == "cdl" and not impl["expressible"]
                ):
                    continue
                hits = hits_for(path, card, language, profile)
                if full or hits:
                    if profile is None:
                        selected[language].add(card["id"])
                    else:
                        profiles[language].add(profile)
                    reasons[f"{language}/{card['id']}/{profile or 'global'}"] = sorted(hits) or [
                        "explicit full audit"
                    ]
    affected = {language: sorted(ids) for language, ids in selected.items()}
    named = {language: sorted(ids) for language, ids in profiles.items()}
    native = any(affected.values()) or any(named.values())
    card_checks = full or any(
        p.startswith(("rules/", "spec/", "classifiers/"))
        or p
        in {"scripts/validate_cards.py", "scripts/validate_roles.py", "scripts/check_sources.py"}
        for p in changed
    )
    validation = [
        json.loads(path.read_bytes())["id"]
        for path in cards
        if full
        or any(
            p.startswith(("spec/", "classifiers/", "scripts/validate", "scripts/check_sources"))
            or p.startswith(path.parent.relative_to(root).as_posix() + "/")
            for p in changed
        )
    ]
    tooling = full or any(
        p.startswith(("scripts/", "conformance/", ".github/"))
        or p in {"pyproject.toml", "uv.lock", "Makefile"}
        for p in changed
    )
    result = {
        language: full
        or bool(affected[language])
        or bool(named[language])
        or package_checks[language]
        for language in LANGUAGES
    }
    result.update(
        cards=card_checks, tooling=tooling, native=native or full, web=bool(changed) or full
    )
    return {
        "jobs": result,
        "rules": affected,
        "profiles": named,
        "validationRules": sorted(validation),
        "changed": sorted(changed),
        "reasons": reasons,
        "full": full,
        "base": base,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--base")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    event = (
        json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        if os.getenv("GITHUB_EVENT_PATH")
        else {}
    )
    full = args.full or os.getenv("OBA_FULL_AUDIT") == "true"
    try:
        base = args.base or ("HEAD" if full else base_ref(args.root, event))
        result = plan(args.root, base, full=full)
    except subprocess.CalledProcessError:
        # Unknown history must never turn missing inputs into an unchanged decision.
        raise SystemExit(
            "Cannot determine the comparison base; fetch history or request an explicit full audit"
        )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    if os.getenv("GITHUB_OUTPUT"):
        with Path(os.environ["GITHUB_OUTPUT"]).open("a") as output:
            for name, needed in result["jobs"].items():
                output.write(f"{name}={str(needed).lower()}\n")
    print(
        json.dumps(
            {
                "jobs": result["jobs"],
                "affectedRules": {k: len(v) for k, v in result["rules"].items()},
            },
            indent=2,
        )
    )
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as summary:
            summary.write("### Changed-input verification plan\n\n")
            for name, needed in result["jobs"].items():
                summary.write(f"- {name}: {'run' if needed else 'unchanged; skip'}\n")
            summary.write(
                "\nFull rule selections and dependency reasons are in the ci-change-plan artifact.\n"
            )


if __name__ == "__main__":
    main()
