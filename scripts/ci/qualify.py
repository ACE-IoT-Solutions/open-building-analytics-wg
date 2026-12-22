"""Qualify changed scopes and rebuild metadata without replaying unchanged rules."""

import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.build_catalog import synchronize  # noqa: E402

PROFILE_STEMS = {
    "oba-unitary-szvav-json-v1": "szvav",
    "openfdd-minimum-oa-postgres-16b34032-v1": "oa1",
    "openfdd-chw-low-dt-postgres-16b34032-v1": "chw1",
    "openfdd-condenser-water-pandas-16b34032-v1": "cw3",
}


def run(*command):
    subprocess.run(command, cwd=ROOT, check=True)


def verify_selected(matrix, plan):
    """Unchanged gaps stay explicit; changed capabilities require genuine passing evidence."""
    errors = []
    known = {row["id"] for row in matrix["rules"]}
    for language, identifiers in plan["rules"].items():
        errors.extend(
            f"Unknown changed rule: {identifier}/{language}"
            for identifier in set(identifiers) - known
        )
    seen_profiles = set()
    for row in matrix["rules"]:
        for language, identifiers in plan["rules"].items():
            if row["id"] in identifiers and row["languages"][language]["status"] != "verified":
                errors.append(f"{row['id']}/{language}: {row['languages'][language]['status']}")
        for profile, scope in row.get("profiles", {}).items():
            for language, cell in scope["languages"].items():
                if cell["status"] == "not implemented":
                    continue
                seen_profiles.add((profile, language))
                if profile in plan["profiles"].get(language, []) and cell["status"] != "verified":
                    errors.append(f"{row['id']}/{profile}/{language}: {cell['status']}")
    expected_profiles = {
        (profile, language)
        for language, profiles in plan["profiles"].items()
        for profile in profiles
    }
    errors.extend(
        f"Unknown or unqualified changed profile: {profile}/{language}"
        for profile, language in expected_profiles - seen_profiles
    )
    if errors:
        raise ValueError("Changed scopes lack passing evidence:\n" + "\n".join(errors))


def main():
    plan_path = Path(os.environ["OBA_CI_CHANGE_PLAN"])
    plan = json.loads(plan_path.read_bytes())
    if plan["full"]:
        run("make", "conformance")
    else:
        for language in ("python", "rust"):
            if not plan["rules"][language]:
                continue
            native = (
                ["python", "-m", "open_building_analytics.conformance"]
                if language == "python"
                else ["cargo", "run", "-p", "oba-cli", "--", "conformance"]
            )
            run(
                sys.executable,
                "-m",
                "conformance.incremental",
                "--language",
                language,
                "--out",
                f"conformance/results/{language}.json",
                "--change-plan",
                str(plan_path),
                "--",
                *native,
                "--rules",
                "{rule}",
                "--out",
                "{out}",
            )
        for language, profiles in plan["profiles"].items():
            for profile in profiles:
                if language not in {"python", "rust"} or profile not in PROFILE_STEMS:
                    raise ValueError(
                        f"Changed profile requires its installed-artifact campaign: {profile}/{language}"
                    )
                native = (
                    ["python", "-m", "open_building_analytics.conformance"]
                    if language == "python"
                    else ["cargo", "run", "-p", "oba-cli", "--", "profile-conformance"]
                )
                run(
                    sys.executable,
                    "-m",
                    "conformance.incremental",
                    "--language",
                    language,
                    "--profile",
                    profile,
                    "--out",
                    f"conformance/profile-results/{PROFILE_STEMS[profile]}-{language}.json",
                    "--",
                    *native,
                    "--profile",
                    profile,
                    "--out",
                    "{out}",
                )
    # SQL/R/Axon/CDL reports arrive from their selected package jobs. This operation
    # reads existing evidence and never upgrades a stale/missing receipt to verified.
    synchronize(ROOT)
    matrix = json.loads((ROOT / "web/public/conformance.json").read_bytes())
    verify_selected(matrix, plan)
    print("Changed scientific scopes verified; unchanged evidence was retained without replay.")


if __name__ == "__main__":
    main()
