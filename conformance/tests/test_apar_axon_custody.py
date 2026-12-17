"""Metadata-only Axon28 guards; no native evaluator or fabricated expected values."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from scripts import apar_axon_custody as axon
from scripts import apar_r_custody as r

ROOT = Path(__file__).resolve().parents[2]
FIRST = "rules/apar/r01/card.yaml"


@pytest.fixture
def owned(tmp_path):
    for source in r.custody_paths(ROOT):
        path = tmp_path / source.relative_to(ROOT)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, path)
    target = tmp_path / FIRST
    target.parent.mkdir(parents=True, exist_ok=True)
    before = (ROOT / axon.PLAN / "root-preimages" / FIRST).read_bytes()
    target.write_bytes(axon.promoted_bytes(before))
    return tmp_path


@pytest.mark.parametrize("relative", sorted(axon.CARDS))
def test_exact_byte_overlay_retains_whole_root_preimage(relative):
    record = axon.inventory(ROOT)[relative]
    before = (ROOT / axon.PLAN / "root-preimages" / relative).read_bytes()
    after = axon.promoted_bytes(before)
    assert axon.sha(after) == record["proposedProductionPostimage"]
    old = json.loads(before)["implementations"]["axon"]
    new = json.loads(after)["implementations"]["axon"]
    assert before.replace(axon.capability_block(old), b"CAPABILITY", 1) == after.replace(
        axon.capability_block(new), b"CAPABILITY", 1
    )


def test_exact_axon_overlay_then_original_r_overlay(owned):
    record = axon.inventory(owned)[FIRST]
    assert axon.preserves_card(owned, FIRST, record["before"])
    original = r.inventory(owned)[FIRST]["before"]
    assert r.preserves_card(owned, FIRST, original)
    assert r.historical_bytes(owned, owned / FIRST) == (owned / r.PREIMAGES / FIRST).read_bytes()
    assert not axon.preserves_card(owned, FIRST, "forged")


@pytest.mark.parametrize(
    "mutation",
    [
        "identity",
        "science",
        "revision",
        "r-capability",
        "axon-path",
        "axon-notes",
        "axon-type",
    ],
)
def test_any_unreviewed_field_cannot_be_peeled(owned, mutation):
    card = json.loads((owned / FIRST).read_bytes())
    changed = deepcopy(card)
    if mutation == "identity":
        changed["id"] = "apar.r1"
    elif mutation == "science":
        changed["parameters"][0]["default"] = 999
    elif mutation == "revision":
        changed["revision"] += 1
    elif mutation == "r-capability":
        changed["implementations"]["r"]["path"] = "foreign.R"
    elif mutation == "axon-path":
        changed["implementations"]["axon"]["path"] = "foreign.axon"
    elif mutation == "axon-notes":
        changed["implementations"]["axon"]["notes"] = "arbitrary claim"
    else:
        changed["implementations"]["axon"]["status"] = True
    (owned / FIRST).write_text(json.dumps(changed))
    assert not axon.preserves_card(owned, FIRST, axon.inventory(owned)[FIRST]["before"])
    assert not r.preserves_card(owned, FIRST, r.inventory(owned)[FIRST]["before"])
