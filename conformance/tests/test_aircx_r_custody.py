"""Exact frozen R17 byte-pair exception, independent of live capability state."""

import json
from pathlib import Path
import shutil

import pytest

from scripts.aircx_r_custody import (
    CARDS,
    INDEX_SHA,
    PROPOSAL,
    custody_paths,
    historical_bytes,
    inventory,
    pair,
    preserves_card,
    sha,
)

ROOT = Path(__file__).resolve().parents[2]
FIRST = "rules/aircx/air.high-duct-pressure/card.yaml"
FIRST_OLD = "64cf0945085a91acf55264403d358e3482fe7c98925f90655260bb1465af22b0"


@pytest.fixture
def owned(tmp_path):
    for source in custody_paths(ROOT):
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    target = tmp_path / FIRST
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((ROOT / PROPOSAL / "postimages" / FIRST).read_bytes())
    return tmp_path


@pytest.mark.parametrize("relative", sorted(CARDS))
def test_only_exact_frozen_preimage_and_postimage_preserve_historical_pin(tmp_path, relative):
    for source in custody_paths(ROOT):
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    row = inventory(tmp_path)[relative]
    before, after = pair(tmp_path, row)
    path = tmp_path / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    for body in (before, after):
        path.write_bytes(body)
        assert preserves_card(tmp_path, relative, row["beforeSha256"])
        assert historical_bytes(tmp_path, path) == before
        assert not preserves_card(tmp_path, relative, row["proposedSha256"])
    old, new = json.loads(before), json.loads(after)
    old_r = old["implementations"].pop("r")
    new_r = new["implementations"].pop("r")
    assert old == new
    assert {key for key in old_r if old_r[key] != new_r[key]} == {"status", "path", "notes"}


def test_frozen_membership_and_original_hand_pin_are_not_inferred_from_live_cards(owned):
    assert len(CARDS) == 17 and len(custody_paths(owned)) == 35
    assert sha((owned / PROPOSAL / "receipt.json").read_bytes()) == INDEX_SHA
    assert inventory(owned)[FIRST]["beforeSha256"] == FIRST_OLD
    assert preserves_card(owned, FIRST, FIRST_OLD)
    assert not preserves_card(owned, FIRST, "forged")


@pytest.mark.parametrize(
    "old,new",
    [
        (b'"revision":1', b'"revision":2'),
        (b'"revision":1', b'"revision":1.0'),
        (b'"status":"draft"', b'"status":"reviewed"'),
        (b"packages/python/", b"foreign/python/"),
        (b"packages/rust/", b"foreign/rust/"),
        (b"packages/r/R/aircx-api.R", b"packages/r/R/foreign.R"),
        (b'"status":"implemented"', b'"status":"verified"'),
    ],
)
def test_science_lexemes_review_and_foreign_capabilities_cannot_project(owned, old, new):
    path = owned / FIRST
    body = path.read_bytes()
    assert old in body
    path.write_bytes(body.replace(old, new, 1))
    assert not preserves_card(owned, FIRST, FIRST_OLD)
    with pytest.raises(ValueError, match="Unreviewed AIRCx R"):
        historical_bytes(owned, path)


def test_same_value_reformatting_is_not_a_capability_admission(owned):
    path = owned / FIRST
    before = path.read_bytes()
    path.write_bytes(before + b"\n")
    assert json.loads(before) == json.loads(path.read_bytes())
    assert not preserves_card(owned, FIRST, FIRST_OLD)


@pytest.mark.parametrize("relative", ["receipt.json", "preimages/" + FIRST, "postimages/" + FIRST])
@pytest.mark.parametrize("missing", [False, True])
def test_changed_or_missing_witness_never_authorizes_current_bytes(owned, relative, missing):
    path = owned / PROPOSAL / relative
    if missing:
        path.unlink()
    else:
        path.write_bytes(path.read_bytes() + b" ")
    assert not preserves_card(owned, FIRST, FIRST_OLD)


@pytest.mark.parametrize(
    "relative",
    ["rules/aircx/unknown/card.yaml", FIRST + " ", FIRST.upper(), "rules/apar/r01/card.yaml"],
)
def test_namespace_and_path_aliases_do_not_expand_exception(relative):
    assert not preserves_card(ROOT, relative, FIRST_OLD)


@pytest.mark.parametrize("key", ["path", "status", "notes", "expressible", "reason", "foreign"])
def test_unknown_r_capability_values_do_not_inherit_the_reviewed_exception(owned, key):
    path = owned / FIRST
    record = inventory(owned)[FIRST]
    body = path.read_text()
    start, end = record["afterRCharacterSpan"]
    capability = json.loads(body[start:end])
    capability[key] = "unreviewed"
    path.write_text(body[:start] + json.dumps(capability) + body[end:])
    assert not preserves_card(owned, FIRST, FIRST_OLD)
