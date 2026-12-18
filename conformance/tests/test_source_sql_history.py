"""Compose exact SQL12 metadata lineage with prior R12 and whole-schema guards."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from conformance.tests.schedule_runtime_admission_support import r12_paths
from scripts import r12_card_custody as r12
from scripts import source_sql_custody as sql
from scripts import source_sql_schema as schema
from scripts.joint_schema_custody import before_joint_schema

ROOT = Path(__file__).resolve().parents[2]
ROWS = tuple(sql.inventory(ROOT).values())
REFUSALS: tuple[type[Exception], ...] = (OSError, ValueError)


@pytest.fixture
def repository(tmp_path):
    for source in r12_paths(ROOT):
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for row in ROWS:
        target = tmp_path / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(sql.pair(ROOT, row)[0])
    target = tmp_path / "spec/rule-card.schema.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(schema.image(ROOT, "before")))
    return tmp_path


def promote(root):
    for row in ROWS:
        (root / row["path"]).write_bytes(sql.pair(root, row)[1])
    (root / "spec/rule-card.schema.json").write_text(json.dumps(schema.image(root, "proposed")))


def test_exact_twelve_cards_and_schema_require_a_coherent_phase(repository):
    assert sql.card_phase(repository) == schema.metadata_phase(repository) == "before"
    promote(repository)
    assert sql.card_phase(repository) == schema.metadata_phase(repository) == "proposed"


@pytest.mark.parametrize("mutation", ("one-card", "schema-only", "cards-only", "schema-title"))
def test_partial_card_or_schema_batches_fail(repository, mutation):
    if mutation == "one-card":
        row = ROWS[0]
        (repository / row["path"]).write_bytes(sql.pair(repository, row)[1])
    elif mutation == "schema-only":
        (repository / "spec/rule-card.schema.json").write_text(
            json.dumps(schema.image(repository, "proposed"))
        )
    else:
        promote(repository)
        document = schema.image(repository, "before" if mutation == "cards-only" else "proposed")
        if mutation == "schema-title":
            document["title"] = "Unreviewed mutation"
        (repository / "spec/rule-card.schema.json").write_text(json.dumps(document))
    with pytest.raises(ValueError):
        schema.metadata_phase(repository)


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["id"])
def test_sql_then_r12_inverse_keeps_exact_original_bytes(repository, row):
    records = json.loads((repository / r12.EVIDENCE / "proposal.json").read_bytes())["records"]
    earlier = next(record for record in records if record["path"] == row["path"])
    before, after = sql.pair(repository, row)
    assert (repository / r12.EVIDENCE / "proposed" / row["path"]).read_bytes() == before
    original = (repository / r12.EVIDENCE / "before" / row["path"]).read_bytes()
    assert sql.sha(original) == earlier["beforeSha256"]
    for current in (before, after):
        (repository / row["path"]).write_bytes(current)
        assert r12.preserves_metadata(repository, row["path"], earlier["beforeSha256"])
        assert r12.historical_bytes(repository, row["path"]) == original
        assert not r12.preserves_metadata(repository, row["path"], "0" * 64)


@pytest.mark.parametrize("mutation", ("foreign", "science", "whitespace", "index", "alias"))
def test_sql_successor_does_not_mask_unknown_r12_changes(repository, mutation):
    promote(repository)
    row = ROWS[0]
    path = repository / row["path"]
    if mutation == "index":
        path = repository / sql.PLAN / "proposal.json"
    elif mutation == "alias":
        path.unlink()
        path.symlink_to(ROOT / sql.PLAN / "after" / row["path"])
    elif mutation in {"foreign", "science"}:
        card = json.loads(path.read_bytes())
        if mutation == "foreign":
            card["implementations"]["python"]["notes"] += " changed"
        else:
            card["title"] += " changed"
        path.write_text(json.dumps(card))
    if mutation in {"index", "whitespace"}:
        path.write_bytes(path.read_bytes() + b" ")
    records = json.loads((repository / r12.EVIDENCE / "proposal.json").read_bytes())["records"]
    earlier = next(record for record in records if record["path"] == row["path"])
    assert not r12.preserves_metadata(repository, row["path"], earlier["beforeSha256"])
    with pytest.raises(REFUSALS):
        r12.historical_bytes(repository, row["path"])


def test_sql_schema_inverse_precedes_existing_whole_document_chain():
    before, after = (schema.image(ROOT, name) for name in ("before", "proposed"))
    assert before_joint_schema(after) == before_joint_schema(before)
    changed = deepcopy(after)
    changed["title"] = "Unreviewed mutation"
    assert before_joint_schema(changed) == changed
