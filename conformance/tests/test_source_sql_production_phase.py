"""Ordinary preparation enforces exact metadata before installed-input access."""

import json
from pathlib import Path
import shutil
from types import SimpleNamespace

import pytest

from packages.sql.harness import source_inputs, source_producer
from packages.sql.tools import source_projection
from scripts import source_sql_custody as custody
from scripts import source_sql_schema as schema

ROOT = Path(__file__).resolve().parents[2]
ROWS = tuple(custody.inventory(ROOT).values())


class Untouched:
    def __init__(self):
        self.accesses = []

    def __getattr__(self, name):
        self.accesses.append(name)
        raise AssertionError("Installed argument touched before metadata guard")


@pytest.fixture
def repository(tmp_path):
    shutil.copytree(ROOT / custody.PLAN, tmp_path / custody.PLAN)
    for row in ROWS:
        target = tmp_path / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(custody.pair(ROOT, row)[1])
    target = tmp_path / "spec/rule-card.schema.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps(schema.image(ROOT, "proposed")))
    return tmp_path


def selected(root):
    return [json.loads((root / ROWS[0]["path"]).read_bytes())]


def test_default_refusal_precedes_schema_and_installed_input_access(repository):
    for row in ROWS:
        (repository / row["path"]).write_bytes(custody.pair(ROOT, row)[0])
    shutil.rmtree(repository / custody.PLAN)
    (repository / "spec/rule-card.schema.json").unlink()
    args = Untouched()
    with pytest.raises(NotImplementedError, match="Selected native source SQL is unavailable"):
        source_producer.prepare(repository, selected(repository), args)
    assert args.accesses == []


@pytest.mark.parametrize("mutation", ("schema", "foreign-card", "lexical-card"))
def test_metadata_change_refuses_before_any_installed_argument(repository, mutation):
    if mutation == "schema":
        (repository / "spec/rule-card.schema.json").write_text(
            json.dumps(schema.image(ROOT, "before"))
        )
    else:
        target = repository / ROWS[0]["path"]
        raw = target.read_bytes()
        if mutation == "foreign-card":
            card = json.loads(raw)
            card["implementations"]["python"]["notes"] += " Unreviewed"
            raw = json.dumps(card).encode()
        else:
            raw += b" "
        target.write_bytes(raw)
    args = Untouched()
    with pytest.raises(ValueError, match="Source SQL|source SQL"):
        source_producer.prepare(repository, selected(repository), args)
    assert args.accesses == []


def test_known_metadata_reaches_existing_explicit_installed_input_gate(repository):
    args = SimpleNamespace(
        source_python=None, source_projection=None, source_projection_sha256=None
    )
    with pytest.raises(ValueError, match="requires explicit installed Python"):
        source_producer.prepare(repository, selected(repository), args)


def test_integrated_schema_reaches_explicit_installed_input_gate(repository):
    target = repository / "spec/rule-card.schema.json"
    target.write_bytes((ROOT / "spec/rule-card.schema.json").read_bytes())
    args = SimpleNamespace(
        source_python=None, source_projection=None, source_projection_sha256=None
    )
    assert schema.metadata_phase(repository) == "proposed"
    with pytest.raises(ValueError, match="requires explicit installed Python"):
        source_producer.prepare(repository, selected(repository), args)
    changed = json.loads(target.read_bytes())
    changed["title"] = "Unreviewed change"
    target.write_text(json.dumps(changed))
    untouched = Untouched()
    with pytest.raises(ValueError, match="postimage changed"):
        source_producer.prepare(repository, selected(repository), untouched)
    assert untouched.accesses == []


def test_projection_and_current_source_gate_pin_schema_and_admission_helpers():
    expected = {
        "spec/rule-card.schema.json",
        "scripts/source_sql_custody.py",
        "scripts/source_sql_schema.py",
        "docs/plans/source-sql-admission-20261218/_generated/schema-before.json.gz",
        "docs/plans/source-sql-admission-20261218/_generated/schema-proposed.json.gz",
    }
    assert expected <= set(source_projection.CONTROL_NAMES)
    assert expected <= source_inputs.required_paths(ROOT)
