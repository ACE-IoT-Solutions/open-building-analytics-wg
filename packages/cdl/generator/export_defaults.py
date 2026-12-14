"""Export declared default generated profiles; configuration evidence, not golden tests."""

import json
from pathlib import Path
import shutil

from packages.cdl.generator.run import bind, registry
from packages.cdl.runner import execute

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]


def main():
    profiles = []
    for card in registry(ROOT).values():
        if card["implementations"]["cdl"]["status"] == "not_implemented":
            continue
        roles = {role["name"]: 0 for role in card["roles"]["required"]}
        for role in ["supply_fan_operating_status", "operating_state"]:
            if role in roles:
                roles[role] = 1
        profile = bind(
            card,
            "card-default-profile",
            [{"timestamp": 1767225600 + t, "roles": roles.copy()} for t in [0, 60]],
            {},
        )
        profile["source"] = "structure-only-default-export-no-golden-assertion"
        profiles.append(profile)
    if not profiles:
        raise SystemExit("No implemented CDL profiles to export")
    output = PACKAGE / "build/generated2/defaults"
    result = execute(profiles, output)
    if result["failed"] or result["unsupported"]:
        raise SystemExit("Default configuration export failed")
    rules = PACKAGE / "rules"
    rules.mkdir(exist_ok=True)
    for profile in profiles:
        identifier = profile["ruleId"]
        for kind in ["", ".execution"]:
            shutil.copy2(
                output / "graphs" / f"{identifier}-card-default-profile{kind}.jsonld",
                rules / f"{identifier}{kind}.jsonld",
            )
    (rules / "default-profiles.json").write_text(
        "[\n" + ",\n".join(json.dumps(p) for p in profiles) + "\n]\n"
    )
    print(f"Exported {len(profiles)} semantic/execution profile pairs; no expected outputs")


if __name__ == "__main__":
    main()
