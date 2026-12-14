"""Reproducible configuration exports, without any numerical expectation or oracle."""

import argparse
from pathlib import Path
from packages.cdl.generator.run import registry, bind
from packages.cdl.runner import execute


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    profiles = []
    for card in registry(args.root.resolve()).values():
        roles = {r["name"]: 0 for r in card["roles"]["required"]}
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
    result = execute(profiles, args.output.resolve())
    if result["failed"] or result["unsupported"]:
        raise SystemExit("Default configuration export failed; this is not a golden test")
    print(f"{len(profiles)} default configurations exported; no new expected values")


if __name__ == "__main__":
    main()
