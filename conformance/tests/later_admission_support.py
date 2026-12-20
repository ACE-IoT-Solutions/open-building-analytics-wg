"""Authenticate later catalog additions before reconstructing earlier acceptance sets."""

from copy import deepcopy
import hashlib
import json

PROFILES = {
    "oba-utility-si-pg17.12-v1": {
        "path": "spec/evaluation-profiles/_generated/utility-si-v1.json",
        "sha256": "5d5af3b3b7554bac1b79ee88f3a725c9621718706e6a52ca9481622f2ecdec24",
    },
    "oba-zone-comfort-si-pandas-v1": {
        "path": "spec/evaluation-profiles/_generated/zone-comfort-v1.json",
        "sha256": "e9b7011fb9eaa57e584e13a9d1836ac20dfccba8e4bfb337f87edbdc62d99fa0",
    },
    "openfdd-vav2-pandas-16b34032-v1": {
        "path": "spec/evaluation-profiles/_generated/terminal-setback-v1.json",
        "sha256": "332773115fffb31182585feb3030f3d34dbbb1fa769a7dc1c6a42eb51ff4dd93",
    },
}
PREVIOUS_REGISTRIES = {
    "ad26b2a632efe15cd7fbb28447599693f7b07e1739348dee31187626970b8b61",
    "b8f3649de729d0814a6cdc2cdcd1739798817e13ba3336e9a7b85b36a25dc088",
}
WITNESSES = {
    "utility": (
        "docs/evidence/utility-si-public-admission-20261218/_generated/metadata-admission.json",
        "e4309e19a6130470b5cd557812d325585e49ad1ef9bd5ffda0b3473ef36608dc",
    ),
    "zone": (
        "packages/python/src/open_building_analytics/zone_comfort/source/_generated/contract.json",
        "e06cffdee8b7536c741cdd39e94423bbc4ce7f261fdeeeb24b84d62a321931d2",
    ),
    "terminal": (
        "docs/evidence/terminal-setback-native-20261219/_generated/COPY-INDEX.json",
        "2f4dc5440a221e902688929713fad97bc81a24fb53cb6d4129abc8d3189a7839",
    ),
}


def snapshot(root, name):
    relative, expected = WITNESSES[name]
    path = root / relative
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError("Aliased later admission witness")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Later admission witness differs")
    return json.loads(raw)


def admitted_cards(root):
    """Use existing admission records, never infer new pins from current card bodies."""
    utility = snapshot(root, "utility")["sixQualifiedMetadataPostimagesExact"]
    result = {
        row["path"]: row["afterSHA256"] for row in utility if row["path"].startswith("rules/")
    }
    result.update({row["path"]: row["sha256"] for row in snapshot(root, "zone")["physicalCards"]})
    logical = "oba-terminal-setback-card-fields-root-successor-20261219/overlay/"
    result.update(
        {
            row["logical"][len(logical) :]: row["sourceSHA256"]
            for row in snapshot(root, "terminal")["files"]
            if row["logical"] == logical + "rules/openfdd/vav-2/card.yaml"
        }
    )
    if len(result) != 6:
        raise ValueError("Later admission card membership differs")
    return result


def custody_paths(root):
    return {root / row[0] for row in WITNESSES.values()} | {
        root / row["path"] for row in PROFILES.values()
    }


def previous_registry(root):
    current = (root / "spec/evaluation-profiles/registry.json").read_bytes()
    document = json.loads(current)
    result = deepcopy(document)
    present = []
    for profile, reference in PROFILES.items():
        if profile not in result["profiles"]:
            continue
        present.append(profile)
        if result["profiles"].pop(profile) != reference:
            raise ValueError("Unreviewed later profile registry entry")
        path = root / reference["path"]
        if any(part.is_symlink() for part in (path, *path.parents)):
            raise ValueError("Aliased later profile membership")
        if hashlib.sha256(path.read_bytes()).hexdigest() != reference["sha256"]:
            raise ValueError("Later profile membership differs")
    raw = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode()
    if hashlib.sha256(raw).hexdigest() not in PREVIOUS_REGISTRIES:
        raise ValueError("Unreviewed registered profile registry snapshot")
    # Authenticate the complete lexical postimage, not only its projected values.
    # Reapply the independently pinned additions in their recorded admission order.
    forward = deepcopy(result)
    for profile in present:
        forward["profiles"][profile] = PROFILES[profile]
    if current != (json.dumps(forward, indent=2, ensure_ascii=False) + "\n").encode():
        raise ValueError("Unreviewed registered profile registry bytes")
    return raw


def preceding_cards(root, cards):
    groups = {
        "utility": {"util-interval", "util-monthly"},
        "zone": {"zone-co2-hi", "zone-rh", "zone-temp-sp"},
        "terminal": {"vav-2"},
    }
    result = list(cards)
    expected: dict[str, str] | None = None
    for group, slugs in groups.items():
        paths = {root / "rules/openfdd" / slug / "card.yaml" for slug in slugs}
        if not paths.intersection(result):
            continue
        if not paths.issubset(result):
            raise ValueError("Historical projection requires the complete later card group")
        previous_registry(root)
        if expected is None:
            expected = admitted_cards(root)
        for path in paths:
            if any(part.is_symlink() for part in (path, *path.parents)):
                raise ValueError("Aliased later card")
            relative = path.relative_to(root).as_posix()
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected[relative]:
                raise ValueError("Unreviewed later card postimage")
        result = [path for path in result if path not in paths]
    return result
