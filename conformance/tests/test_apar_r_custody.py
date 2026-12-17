"""The R28 historical exception accepts only its independently frozen postimages."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from scripts.apar_axon_custody import before_axon_bytes
from scripts.apar_r_custody import (
    AUTHORITY,
    CARDS,
    PREIMAGES,
    capability_block,
    custody_paths,
    historical_bytes,
    inventory,
    preserves_card,
    promoted_bytes,
)

ROOT = Path(__file__).resolve().parents[2]
FIRST = "rules/apar/r01/card.yaml"


@pytest.mark.parametrize("relative", sorted(CARDS))
def test_exact_original_and_qualified_bytes_preserve_all_other_source(relative):
    pins = inventory(ROOT)[relative]
    before = (ROOT / PREIMAGES / relative).read_bytes()
    # Authenticate and peel only the separately frozen Axon capability block.
    # R's older witness must still reconstruct the entire remaining card exactly.
    current = before_axon_bytes(ROOT, relative, (ROOT / relative).read_bytes())
    assert preserves_card(ROOT, relative, pins["before"])
    assert not preserves_card(ROOT, relative, "forged")
    assert promoted_bytes(before) == current
    assert historical_bytes(ROOT, ROOT / relative) == before
    old, new = json.loads(before), json.loads(current)
    old_r = old["implementations"].pop("r")
    new_r = new["implementations"].pop("r")
    assert old == new
    assert {key for key in old_r if old_r[key] != new_r[key]} == {"path", "status", "notes"}
    assert before.count(b"5.0e-324") == current.count(b"5.0e-324")
    if relative == FIRST:
        assert b"5.0e-324" in before  # Rule 28 has no role-local EWMA parameter.


@pytest.fixture
def owned(tmp_path):
    for source in [*custody_paths(ROOT), ROOT / FIRST]:
        destination = tmp_path / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    return tmp_path


def test_unavailable_preimage_is_also_an_exact_supported_historical_state(owned):
    before = (owned / PREIMAGES / FIRST).read_bytes()
    (owned / FIRST).write_bytes(before)
    assert preserves_card(owned, FIRST, inventory(owned)[FIRST]["before"])
    assert historical_bytes(owned, owned / FIRST) == before


@pytest.mark.parametrize("key", ["path", "status", "notes", "expressible", "reason", "foreign"])
def test_any_other_r_record_is_refused_without_normalizing_scientific_numbers(owned, key):
    path = owned / FIRST
    body = path.read_bytes()
    capability = json.loads(body)["implementations"]["r"]
    changed = deepcopy(capability)
    changed[key] = "foreign"
    original = capability_block(capability)
    assert body.count(original) == 1
    path.write_bytes(body.replace(original, capability_block(changed), 1))
    assert not preserves_card(owned, FIRST, inventory(owned)[FIRST]["before"])
    with pytest.raises(ValueError, match="Unreviewed APAR R"):
        historical_bytes(owned, path)


@pytest.mark.parametrize(
    "old,new",
    [
        (b'"revision": 1', b'"revision": 2'),
        (b'"status": "draft"', b'"status": "reviewed"'),
        (b'"quantityKind": "temperature"', b'"quantityKind": "pressure"'),
        (b'"min": 5.0e-324', b'"min": 1e-323'),
        (b'"ruleNumber": 1', b'"ruleNumber": 2'),
        (b'"op": "lt"', b'"op": "gt"'),
        (b"packages/python/src/open_building_analytics/apar/__init__.py", b"foreign.py"),
        (b"packages/rust/crates/oba-rules/src/apar/mod.rs", b"foreign.rs"),
    ],
)
def test_science_review_and_other_language_changes_cannot_project(owned, old, new):
    path = owned / FIRST
    body = path.read_bytes()
    assert old in body
    path.write_bytes(body.replace(old, new, 1))
    assert not preserves_card(owned, FIRST, inventory(owned)[FIRST]["before"])


@pytest.mark.parametrize(
    "old,new",
    [
        (b'"min": 5.0e-324', b'"min": 5e-324'),
        (b'"unit": "\\u00b0C"', '"unit": "°C"'.encode("utf-8")),
        (b"{\n", b"{ \n"),
    ],
)
def test_same_value_lexical_edits_are_not_capability_admission(owned, old, new):
    path = owned / FIRST
    body = path.read_bytes()
    assert old in body
    changed = body.replace(old, new, 1)
    assert json.loads(changed) == json.loads(body)
    path.write_bytes(changed)
    assert not preserves_card(owned, FIRST, inventory(owned)[FIRST]["before"])


@pytest.mark.parametrize("target", [AUTHORITY, PREIMAGES / "index.json", PREIMAGES / FIRST])
def test_changed_custody_witnesses_never_authorize_current_bytes(owned, target):
    pins = inventory(owned)[FIRST]
    path = owned / target
    path.write_bytes(path.read_bytes() + b" ")
    assert not preserves_card(owned, FIRST, pins["before"])


@pytest.mark.parametrize(
    "relative",
    [
        "rules/apar/r29/card.yaml",
        "rules/APAR/r01/card.yaml",
        "rules/vpacc/airflow/card.yaml",
        FIRST + " ",
    ],
)
def test_no_other_rule_alias_or_namespace_is_admitted(relative):
    assert not preserves_card(ROOT, relative, "forged")
