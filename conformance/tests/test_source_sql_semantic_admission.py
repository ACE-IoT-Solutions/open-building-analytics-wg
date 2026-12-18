"""Prospective SQL paths must satisfy each existing family metadata validator."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from scripts import source_sql_custody as custody
from scripts.economizer_metadata import validate_economizer
from scripts.reset_trim_metadata import validate_reset_trim
from scripts.schedule_runtime_metadata import validate_schedule_runtime

ROOT = Path(__file__).resolve().parents[2]
ROWS = tuple(custody.inventory(ROOT).values())


def validator(identifier):
    if identifier.startswith("openfdd.econ-"):
        return validate_economizer
    if identifier in {"openfdd.reset-1", "openfdd.trim-1"}:
        return validate_reset_trim
    return validate_schedule_runtime


@pytest.fixture
def context(tmp_path):
    for name in ("spec", "docs"):
        (tmp_path / name).symlink_to(ROOT / name)

    def prepare(row, raw):
        source = ROOT / row["path"]
        folder = tmp_path / Path(row["path"]).parent
        folder.mkdir(parents=True, exist_ok=True)
        for member in source.parent.iterdir():
            if member.name != "card.yaml":
                (folder / member.name).symlink_to(member)
        card = folder / "card.yaml"
        card.write_bytes(raw)
        return card, tmp_path

    return prepare


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["id"])
@pytest.mark.parametrize("state", ("before", "after"))
def test_exact_existing_and_prospective_paths_satisfy_family_metadata(row, state, context):
    before, after = custody.pair(ROOT, row)
    card, root = context(row, before if state == "before" else after)
    assert validator(row["id"])(card, root) == []


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["id"])
@pytest.mark.parametrize("mutation", ("wrong-sql-path", "foreign-capability"))
def test_sql_admission_keeps_existing_capability_rejections(row, mutation, context):
    _, after = custody.pair(ROOT, row)
    changed = deepcopy(json.loads(after))
    language = "sql" if mutation == "wrong-sql-path" else "cdl"
    changed["implementations"][language].update(status="implemented", path="unreviewed.sql")
    card, root = context(row, json.dumps(changed).encode())
    errors = validator(row["id"])(card, root)
    assert len(errors) == 1
    assert language in errors[0]
