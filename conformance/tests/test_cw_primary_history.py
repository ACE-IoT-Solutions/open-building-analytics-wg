"""Whole primary-CW custody for historical tests; no native or oracle calls."""

import json
from pathlib import Path
import shutil

import jsonschema
import pytest

from conformance.condenser_water_protocol import MANIFEST, RULES, SOURCE
from conformance.tests.cw_primary_history_support import custody_paths, preceding_cards
from scripts.cw_primary.custody import before_primary_cw_roles
from scripts.utility_si_roles import before_utility_si_roles

ROOT = Path(__file__).resolve().parents[2]
REFUSALS: tuple[type[Exception], ...] = (ValueError, OSError, KeyError, jsonschema.ValidationError)


@pytest.fixture
def context(tmp_path):
    for path in custody_paths(ROOT):
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    return tmp_path


def cards(root):
    return [root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml" for rule in RULES]


def test_exact_qualified_three_cards_are_projected(context):
    untouched = context / "rules/openfdd/unrelated/card.yaml"
    assert preceding_cards(context, cards(context) + [untouched]) == [untouched]


def test_exact_preserved_unavailable_metadata_is_projected(context):
    evidence = ROOT / "docs/evidence/cw3-qualified-postimages-20261217/_generated"
    for row in json.loads((evidence / "ledger.json").read_bytes())["files"]:
        target = context / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(evidence / "before" / row["path"], target)
    assert preceding_cards(context, cards(context)) == []


@pytest.mark.parametrize("mutation", ["card", "sibling", "request", "manifest", "mirror"])
def test_unknown_or_incomplete_custody_is_not_projected(context, mutation):
    if mutation == "card":
        path = cards(context)[0]
    elif mutation == "sibling":
        path = cards(context)[1]
    elif mutation == "manifest":
        path = context / MANIFEST
    elif mutation == "mirror":
        path = context / SOURCE / "authority-index.json"
        path.unlink()
        with pytest.raises(REFUSALS):
            preceding_cards(context, cards(context))
        return
    else:
        index = json.loads((context / SOURCE / "authority-index.json").read_bytes())
        path = context / next(
            row["path"] for row in index["files"] if row["path"].endswith("request.json")
        )
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(REFUSALS):
        preceding_cards(context, cards(context))


def test_partial_card_list_is_not_projected(context):
    with pytest.raises(ValueError, match="all three"):
        preceding_cards(context, cards(context)[:2])


def test_cw_role_inverse_accepts_only_exact_reviewed_full_document():
    current = json.loads((ROOT / "spec/roles/oba-roles.json").read_bytes())
    from scripts.zone_comfort.inverse import before_zone_roles

    current = before_zone_roles(current)
    original = before_primary_cw_roles(current)
    previous = before_utility_si_roles(current)
    assert len(current["roles"]) == 134 and len(previous["roles"]) == 132
    assert len(original["roles"]) == 103
    assert before_primary_cw_roles(previous) == original
    assert current["roles"][:103] == original["roles"]
    assert before_primary_cw_roles(original) == original
    changed = json.loads(json.dumps(current))
    changed["roles"][0]["description"] = "Unreviewed older role change"
    assert before_primary_cw_roles(changed) == changed
    added = json.loads(json.dumps(current))
    added["roles"][-1]["description"] = "Unreviewed added role change"
    assert before_primary_cw_roles(added) == added
