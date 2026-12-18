"""Authenticate the three later primary-CW cards before older catalog assertions."""

from pathlib import Path

from conformance.condenser_water_protocol import (
    MANIFEST,
    PATHS,
    REGISTRY,
    RULES,
    SOURCE,
    UNAVAILABLE_CARDS,
    capability,
    contract,
    membership,
    sha,
)
from conformance.unitary_fcu import loads


def preceding_cards(root: Path, cards: list[Path]) -> list[Path]:
    later = {root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml" for rule in RULES}
    if not later.intersection(cards):
        return cards
    if not later.issubset(cards):
        raise ValueError("Historical projection requires all three primary-CW cards")
    manifest, reference = membership(root)
    if manifest["availability"] == "qualified":
        for path in later:
            for language in PATHS:
                capability(root, loads(path.read_bytes()), language, reference)
    elif manifest["availability"] == "metadata_only":
        for rule in RULES:
            path = root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
            if sha(path.read_bytes()) != UNAVAILABLE_CARDS[rule]:
                raise ValueError("Historical projection requires exact unavailable CW cards")
    else:
        raise ValueError("Unknown primary-CW membership state")
    return [path for path in cards if path not in later]


def custody_paths(root: Path) -> set[Path]:
    """Complete metadata-only closure; no native evaluator or installed artifact runs."""
    native = contract(root)
    index = loads((root / SOURCE / "authority-index.json").read_bytes())
    names = {row["path"] for row in index["files"]} | set(native["mutableQualificationFiles"])
    names.update(PATHS.values())
    names.update(
        {
            MANIFEST,
            REGISTRY,
            "spec/profile-registry.schema.json",
            "spec/profile-membership-v3.schema.json",
            "spec/profile-capability-v3.schema.json",
        }
    )
    for module in (
        "packages/python/src/open_building_analytics/condenser_water",
        "packages/rust/crates/oba-rules/src/condenser_water",
    ):
        names.update(
            module + "/source/_generated/" + name
            for name in ("contract.json", "authority-index.json")
        )
    return {root / name for name in names}
