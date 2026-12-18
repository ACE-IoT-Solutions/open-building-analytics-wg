"""The R3 historical exception accepts only its independently frozen postimages."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from scripts.vpacc_r_custody import (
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
FIRST = "rules/vpacc/airflow/card.yaml"


@pytest.mark.parametrize("relative", sorted(CARDS))
def test_exact_original_and_qualified_bytes_preserve_all_other_source(relative):
    pins = inventory(ROOT)[relative]
    before = (ROOT / PREIMAGES / relative).read_bytes()
    current = (ROOT / relative).read_bytes()
    from scripts.vpacc_sql_custody import before_sql_bytes

    # The separately authenticated SQL promotion follows this historical R epoch.
    current = before_sql_bytes(ROOT, relative, current)
    assert preserves_card(ROOT, relative, pins["before"])
    assert not preserves_card(ROOT, relative, "forged")
    assert promoted_bytes(before) == current
    assert historical_bytes(ROOT, ROOT / relative) == before
    old, new = json.loads(before), json.loads(current)
    old_r = old["implementations"].pop("r")
    new_r = new["implementations"].pop("r")
    assert old == new
    assert {key for key in old_r if old_r[key] != new_r[key]} == {"path", "status", "notes"}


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
    with pytest.raises(ValueError, match="Unreviewed VPACC R"):
        historical_bytes(owned, path)


@pytest.mark.parametrize("target", [PREIMAGES / "index.json", PREIMAGES / FIRST])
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
        "rules/apar/r01/card.yaml",
        FIRST + " ",
    ],
)
def test_no_other_rule_alias_or_namespace_is_admitted(relative):
    assert not preserves_card(ROOT, relative, "forged")


def test_schema_projection_is_exact_and_unknown_mutations_remain_visible():
    from scripts.vpacc_r_custody import SCHEMA_BEFORE, before_vpacc_r, canonical_sha

    current = json.loads((ROOT / "spec/rule-card.schema.json").read_bytes())
    from scripts.chilled_water.custody import before_chilled_water

    assert canonical_sha(before_vpacc_r(before_chilled_water(current))) == SCHEMA_BEFORE
    changed = deepcopy(current)
    changed["title"] = "Unreviewed"
    assert before_vpacc_r(changed) == changed


@pytest.mark.parametrize("mutation", ["revision", "python", "whitespace"])
def test_non_r_source_changes_never_project(owned, mutation):
    path = owned / FIRST
    body = path.read_bytes()
    if mutation == "revision":
        changed = body.replace(b'"revision": 1', b'"revision": 999', 1)
    elif mutation == "python":
        changed = body.replace(b"open_building_analytics/vpacc/public.py", b"foreign.py", 1)
    else:
        changed = body + b" "
        assert json.loads(changed) == json.loads(body)
    assert changed != body
    path.write_bytes(changed)
    assert not preserves_card(owned, FIRST, inventory(owned)[FIRST]["before"])
