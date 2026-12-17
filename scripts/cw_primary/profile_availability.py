"""Metadata-only make dispatch; unavailable produces no report, malformed fails closed."""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from conformance.condenser_water_protocol import (
    PATHS,
    RULES,
    UNAVAILABLE_CARDS,
    capability,
    membership,
    sha,
)
from conformance.unitary_fcu import loads


def available(root: Path) -> bool:
    manifest, reference = membership(root)
    if manifest["availability"] == "metadata_only":
        for rule in RULES:
            path = root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
            if sha(path.read_bytes()) != UNAVAILABLE_CARDS[rule]:
                raise ValueError("Partial qualification is not an unavailable default")
        return False
    for rule in RULES:
        path = root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
        for language in PATHS:
            capability(root, loads(path.read_bytes()), language, reference)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if not available(args.root.resolve()):
        print("CW primary profile is metadata-only; no native report generated.")
        return 0
    if args.run:
        return subprocess.run(["make", "conformance-cw-primary"], cwd=args.root).returncode
    print("CW primary metadata is qualified; actual native execution is still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
