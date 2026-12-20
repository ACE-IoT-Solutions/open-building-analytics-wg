"""Later metadata can be peeled only while every earlier proof input stays intact."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from conformance.tests.later_admission_support import (
    PROFILES,
    admitted_cards,
    custody_paths,
    preceding_cards,
    previous_registry,
)
from scripts.terminal_setback.roles_custody import before_terminal_setback_roles

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def registry_root(tmp_path):
    paths = ["spec/evaluation-profiles/registry.json", *(r["path"] for r in PROFILES.values())]
    for relative in paths:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)
    return tmp_path


def test_exact_later_entries_restore_the_original_four_profile_registry(registry_root):
    result = json.loads(previous_registry(registry_root))
    assert len(result["profiles"]) == 4
    assert not set(result["profiles"]) & PROFILES.keys()


def test_unknown_profile_is_not_hidden_by_projection(registry_root):
    path = registry_root / "spec/evaluation-profiles/registry.json"
    document = json.loads(path.read_bytes())
    document["profiles"]["unreviewed"] = document["profiles"][next(iter(PROFILES))]
    path.write_text(json.dumps(document))
    with pytest.raises(ValueError, match="Unreviewed registered"):
        previous_registry(registry_root)


def test_changed_old_profile_is_not_hidden_by_projection(registry_root):
    path = registry_root / "spec/evaluation-profiles/registry.json"
    document = json.loads(path.read_bytes())
    document["profiles"]["oba-unitary-szvav-json-v1"]["sha256"] = "0" * 64
    path.write_text(json.dumps(document))
    with pytest.raises(ValueError, match="Unreviewed registered"):
        previous_registry(registry_root)


def test_changed_later_reference_is_rejected(registry_root):
    path = registry_root / "spec/evaluation-profiles/registry.json"
    document = json.loads(path.read_bytes())
    document["profiles"][next(iter(PROFILES))]["sha256"] = "0" * 64
    path.write_text(json.dumps(document))
    with pytest.raises(ValueError, match="Unreviewed later"):
        previous_registry(registry_root)


def test_changed_later_membership_body_is_rejected(registry_root):
    path = registry_root / next(iter(PROFILES.values()))["path"]
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="membership differs"):
        previous_registry(registry_root)


@pytest.mark.parametrize("suffix", [b" ", b"\n"])
def test_same_value_registry_lexical_changes_are_rejected(registry_root, suffix):
    path = registry_root / "spec/evaluation-profiles/registry.json"
    original = path.read_bytes()
    path.write_bytes(original + suffix)
    assert json.loads(path.read_bytes()) == json.loads(original)
    with pytest.raises(ValueError, match="registry bytes"):
        previous_registry(registry_root)


def test_reordering_only_later_entries_is_not_a_byte_preservation_exception(registry_root):
    path = registry_root / "spec/evaluation-profiles/registry.json"
    original = json.loads(path.read_bytes())
    document = deepcopy(original)
    for profile in PROFILES:
        del document["profiles"][profile]
    for profile in reversed(PROFILES):
        document["profiles"][profile] = PROFILES[profile]
    assert document == original
    path.write_text(json.dumps(document, indent=2) + "\n")
    with pytest.raises(ValueError, match="registry bytes"):
        previous_registry(registry_root)


def test_incomplete_later_group_is_rejected():
    with pytest.raises(ValueError, match="complete later card group"):
        preceding_cards(ROOT, [ROOT / "rules/openfdd/zone-co2-hi/card.yaml"])


def test_changed_later_card_cannot_disappear_from_an_old_catalog_check(registry_root):
    paths = custody_paths(ROOT)
    paths.update(ROOT / path for path in admitted_cards(ROOT))
    for source in paths:
        destination = registry_root / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    cards = sorted((registry_root / "rules").glob("*/*/card.yaml"))
    assert preceding_cards(registry_root, cards) == []
    cards[0].write_bytes(cards[0].read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Unreviewed later card"):
        preceding_cards(registry_root, cards)


def test_changed_admission_witness_is_rejected(registry_root):
    for source in custody_paths(ROOT):
        destination = registry_root / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    source = (
        registry_root
        / "packages/python/src/open_building_analytics/zone_comfort/source/_generated/contract.json"
    )
    source.write_bytes(source.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="witness differs"):
        admitted_cards(registry_root)


def test_terminal_roles_restore_the_unchanged_predecessor():
    current = json.loads((ROOT / "spec/roles/oba-roles.json").read_bytes())
    original = deepcopy(current)
    result = before_terminal_setback_roles(current)
    prior = json.loads(
        (
            ROOT / "docs/evidence/zone-comfort-native-20261218/shared-inverse/roles/after.json"
        ).read_bytes()
    )
    assert result == prior
    assert len(current["roles"]) - len(result["roles"]) == 2
    assert current == original


@pytest.mark.parametrize("name", ["zone_air_temperature", "terminal_setback_zone_air_temperature"])
def test_unknown_role_edits_are_never_peeled(name):
    document = json.loads((ROOT / "spec/roles/oba-roles.json").read_bytes())
    next(row for row in document["roles"] if row["name"] == name)["unit"] = "unreviewed"
    assert before_terminal_setback_roles(document) == document
