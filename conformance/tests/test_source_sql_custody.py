"""Exact metadata lineage controls; no source evaluators or database imports."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from scripts import source_sql_custody as cards
from scripts import source_sql_schema as schema

ROOT = Path(__file__).resolve().parents[2]
ROWS = tuple(cards.inventory(ROOT).values())


@pytest.fixture
def context(tmp_path):
    shutil.copytree(ROOT / cards.PLAN, tmp_path / cards.PLAN)
    for row in ROWS:
        target = tmp_path / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / cards.PLAN / "before" / row["path"]).read_bytes())
    return tmp_path


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["id"])
def test_exact_complete_card_pairs_preserve_original_bytes(row):
    before, after = cards.pair(ROOT, row)
    assert cards.before_sql_bytes(ROOT, row["path"], before) == before
    assert cards.before_sql_bytes(ROOT, row["path"], after) == before
    assert cards.sha(before) == row["before"]
    assert cards.sha(after) == row["proposed"]


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["id"])
def test_foreign_capability_change_never_receives_sql_exception(row):
    before, after = cards.pair(ROOT, row)
    changed = json.loads(after)
    changed["implementations"]["python"]["notes"] = "Unreviewed foreign capability"
    raw = json.dumps(changed, indent=2).encode() + b"\n"
    with pytest.raises(ValueError, match="Unreviewed"):
        cards.before_sql_bytes(ROOT, row["path"], raw)
    assert raw != before


def test_preservation_requires_exact_original_hash_and_current_postimage(context):
    row = ROWS[0]
    before, after = cards.pair(context, row)
    current = context / row["path"]
    current.write_bytes(after)
    assert cards.preserves_card(context, row["path"], row["before"])
    assert not cards.preserves_card(context, row["path"], "0" * 64)
    current.write_bytes(after + b" ")
    assert not cards.preserves_card(context, row["path"], row["before"])
    current.write_bytes(before)
    assert cards.preserves_card(context, row["path"], row["before"])


@pytest.mark.parametrize("mutation", ("index", "missing-witness", "aliased-witness"))
def test_changed_or_borrowed_authority_is_refused(context, mutation):
    row = ROWS[0]
    if mutation == "index":
        index = context / cards.PLAN / "proposal.json"
        index.write_bytes(index.read_bytes() + b" ")
    else:
        witness = context / cards.PLAN / "after" / row["path"]
        witness.unlink()
        if mutation == "aliased-witness":
            witness.symlink_to(ROOT / cards.PLAN / "after" / row["path"])
    assert not cards.preserves_card(context, row["path"], row["before"])


def test_other_card_bytes_are_never_normalized():
    relative = "rules/oba/sensor/flatline/card.yaml"
    raw = b"opaque unrelated record"
    assert cards.before_sql_bytes(ROOT, relative, raw) is raw
    assert not cards.preserves_card(ROOT, relative, cards.sha(raw))


def test_complete_schema_has_only_authenticated_forward_and_inverse_images():
    before = schema.image(ROOT, "before")
    after = schema.proposed_schema(before, ROOT)
    assert schema.canonical(after) == schema.AFTER
    assert schema.before_source_sql_schema(after, ROOT) == before
    assert schema.before_source_sql_schema(before, ROOT) == before
    changed = deepcopy(after)
    changed["title"] = "Unreviewed schema mutation"
    assert schema.before_source_sql_schema(changed, ROOT) == changed
    with pytest.raises(ValueError, match="pre-schema"):
        schema.proposed_schema(changed, ROOT)


def test_schema_witness_mutation_or_absence_is_not_a_new_image(context):
    after = schema.image(context, "proposed")
    witness = context / cards.PLAN / "schema-before.json.gz"
    witness.write_bytes(witness.read_bytes() + b" ")
    with pytest.raises(ValueError, match="witness"):
        schema.before_source_sql_schema(after, context)
    witness.unlink()
    with pytest.raises(ValueError, match="Missing"):
        schema.before_source_sql_schema(after, context)
