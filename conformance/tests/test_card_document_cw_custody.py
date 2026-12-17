"""Metadata reader and exact historical projections; no evaluator execution."""

import json
from pathlib import Path
import struct

from scripts.card_document import read_card
from scripts.cw_primary.custody import AFTER, BEFORE, before_primary_cw, canonical
from scripts.schedule_runtime_metadata import validate_custody

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/evidence/cw3-schema-custody-20261217/_generated"


def test_json_card_subnormal_is_a_number_not_yaml_string(tmp_path):
    path = tmp_path / "card.yaml"
    path.write_text('{"min":5e-324,"negativeZero":-0.0}')
    card = read_card(path)
    assert type(card["min"]) is float
    assert struct.pack(">d", card["min"]).hex() == "0000000000000001"
    assert struct.pack(">d", card["negativeZero"]).hex() == "8000000000000000"


def test_non_json_yaml_card_remains_supported(tmp_path):
    path = tmp_path / "card.yaml"
    path.write_text("id: sample\nrevision: 1\n")
    assert read_card(path) == {"id": "sample", "revision": 1}


def test_only_whole_reviewed_schema_projects_to_exact_preimage():
    current = json.loads((EVIDENCE / "rule-card-after.json").read_bytes())
    original = json.loads((EVIDENCE / "rule-card-before.json").read_bytes())
    assert canonical(current) == AFTER and canonical(original) == BEFORE
    assert before_primary_cw(current) == original
    assert canonical(current) == AFTER
    current["properties"]["revision"] = {"const": 999}
    assert before_primary_cw(current) == current
    assert canonical(current) != AFTER


def test_prior_schedule_custody_still_checks_protected_source():
    assert validate_custody(ROOT) == []
