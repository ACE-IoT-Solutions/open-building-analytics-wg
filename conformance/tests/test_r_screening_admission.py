"""R capability policy and immutable science, without a detector replay."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from scripts.r_screening_admission import (
    IMPLEMENTATION,
    NOTES_ORIGINAL,
    RULES,
    before_card,
    before_schema,
    capability,
    promoted,
    promoted_notes,
    proposed_schema,
    preserves_notes,
)
from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/evidence/r-screening-admission-20261217/_generated"
BASELINE = json.loads((EVIDENCE / "catalog-before.json").read_bytes())


@pytest.fixture
def proposed_validator():
    original = validator("rule-card.schema.json", ROOT)
    before = json.loads((EVIDENCE / "before/spec/rule-card.schema.json").read_bytes())
    return original.evolve(schema=proposed_schema(before))


@pytest.mark.parametrize("rule_id", RULES)
def test_addition_preserves_science_and_accepts_only_fixed_path(proposed_validator, rule_id):
    before = BASELINE[rule_id]
    after = promoted(before)
    proposed_validator.validate(before)
    proposed_validator.validate(after)
    assert before["revision"] + 1 == after["revision"]
    assert after["implementations"]["r"] == capability()
    restored = deepcopy(after)
    restored["revision"] = before["revision"]
    restored["implementations"]["r"] = before["implementations"]["r"]
    assert restored == before
    for status, path in (
        ("implemented", None),
        ("not_implemented", IMPLEMENTATION),
        ("verified", "packages/r/R/aircx-api.R"),
    ):
        wrong = deepcopy(after)
        wrong["implementations"]["r"].update(status=status, path=path)
        assert not proposed_validator.is_valid(wrong)


@pytest.mark.parametrize("rule_id", RULES)
@pytest.mark.parametrize("mutation", ["id", "sourceRuleId", "family", "pipeline"])
def test_native_r_cannot_claim_foreign_identity_or_pipeline(proposed_validator, rule_id, mutation):
    card = promoted(BASELINE[rule_id])
    if mutation == "id":
        card["id"] = "openfdd.foreign"
    elif mutation == "sourceRuleId":
        card["pipeline"]["sourceScreening"]["sourceRuleId"] = "FC1"
    elif mutation == "family":
        card["family"] = "oba"
    else:
        card["pipeline"] = {"confirmation": {"secondsParameter": "confirmationSeconds"}}
    assert not proposed_validator.is_valid(card)


def test_reverse_path_cannot_select_screening_on_a_canonical_rule(proposed_validator):
    card = deepcopy(BASELINE["g36.mzvav.fc01"])
    proposed_validator.validate(card)
    card["implementations"]["r"] = capability()
    assert not proposed_validator.is_valid(card)


def test_other_112_existing_cards_remain_valid(proposed_validator):
    others = [card for rule_id, card in BASELINE.items() if rule_id not in RULES]
    assert len(others) == 112
    for card in others:
        proposed_validator.validate(card)


def test_live_schema_agrees_with_actual_r_admission_and_rejects_foreign_ids():
    current = validator("rule-card.schema.json", ROOT)
    for rule_id in RULES:
        path = ROOT / f"rules/openfdd/{rule_id.removeprefix('openfdd.')}/card.yaml"
        card = json.loads(path.read_bytes())
        current.validate(card)
        if card["implementations"]["r"]["status"] == "not_implemented":
            assert not current.is_valid(promoted(card))
        else:
            assert card["implementations"]["r"] == capability()
            card["id"] = "openfdd.foreign"
            assert not current.is_valid(card)


@pytest.mark.parametrize("rule_id", RULES)
def test_only_current_availability_paragraph_changes(rule_id):
    name = f"rules/openfdd/{rule_id.removeprefix('openfdd.')}/notes.md"
    before = (EVIDENCE / "before" / name).read_text()
    after = promoted_notes(before)
    assert after == (EVIDENCE / "proposed" / name).read_text()
    assert (
        before.split("### Current native admission")[0]
        == after.split("### Current native admission")[0]
    )
    assert "All six language capabilities remain unavailable" in after
    assert "native R implement" in after


def test_exact_full_schema_inverse_preserves_prior_document():
    before = json.loads((EVIDENCE / "before/spec/rule-card.schema.json").read_bytes())
    after = json.loads((EVIDENCE / "proposed/spec/rule-card.schema.json").read_bytes())
    assert before_schema(after) == before
    assert before_schema(before) == before
    assert proposed_schema(before) == after


@pytest.mark.parametrize("mutation", ["foreign", "id", "family", "pipeline", "guard"])
def test_unknown_schema_changes_cannot_be_hidden_by_historical_projection(mutation):
    changed = json.loads((EVIDENCE / "proposed/spec/rule-card.schema.json").read_bytes())
    if mutation == "foreign":
        changed["description"] = "An unrelated unreviewed change"
    elif mutation == "guard":
        changed["allOf"].pop()
    else:
        changed["allOf"][-1]["then"]["properties"][mutation] = {}
    assert before_schema(changed) == changed


@pytest.mark.parametrize("rule_id", RULES)
def test_exact_card_inverse_rejects_unreviewed_metadata_and_lexical_changes(rule_id):
    name = f"rules/openfdd/{rule_id.removeprefix('openfdd.')}/card.yaml"
    before = (EVIDENCE / "before" / name).read_bytes()
    after = (EVIDENCE / "proposed" / name).read_bytes()
    assert before_card(ROOT, name, after) == before
    assert before_card(ROOT, name, after + b"\n") == after + b"\n"
    changed = json.loads(after)
    changed["implementations"]["r"]["notes"] += " Unreviewed claim."
    body = json.dumps(changed).encode()
    assert before_card(ROOT, name, body) == body


@pytest.mark.parametrize("name", NOTES_ORIGINAL)
def test_notes_custody_accepts_only_two_exact_availability_updates(tmp_path, name):
    old_hash = NOTES_ORIGINAL[name]
    assert preserves_notes(ROOT, name, old_hash)
    paths = [
        EVIDENCE / "proposal.json",
        EVIDENCE / "before-sql-notes" / name,
        EVIDENCE / "before" / name,
    ]
    for path in paths:
        destination = tmp_path / path.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(path.read_bytes())
    live = tmp_path / name
    live.parent.mkdir(parents=True, exist_ok=True)
    for epoch in ("before", "proposed"):
        body = (EVIDENCE / epoch / name).read_bytes()
        live.write_bytes(body)
        assert preserves_notes(tmp_path, name, old_hash)
        live.write_bytes(body + b"\nUnreviewed teaching claim.\n")
        assert not preserves_notes(tmp_path, name, old_hash)
    live.write_bytes((EVIDENCE / "proposed" / name).read_bytes())
    assert not preserves_notes(tmp_path, name, "0" * 64)
    witness = tmp_path / (EVIDENCE / "before-sql-notes" / name).relative_to(ROOT)
    witness.write_bytes(witness.read_bytes() + b"\n")
    assert not preserves_notes(tmp_path, name, old_hash)


def test_generated_index_changes_only_the_six_admitted_card_revisions(tmp_path):
    from scripts.schedule_runtime_metadata import preserves_generated_index

    before = json.loads((EVIDENCE / "before/rules/index.yaml").read_bytes())
    body = (EVIDENCE / "proposed/rules/index.yaml").read_bytes()
    after = json.loads(body)
    assert len(before["rules"]) == len(after["rules"]) == 118
    expected = deepcopy(before)
    for row in expected["rules"]:
        if row["id"] in RULES:
            row["revision"] += 1
    assert after == expected
    destination = tmp_path / "rules/index.yaml"
    destination.parent.mkdir()
    destination.write_bytes(body)
    original_sha = "326cf123f418067546d69ae80dbff83b4729680db69ec52512b3de1678236b55"
    assert preserves_generated_index(tmp_path, "rules/index.yaml", original_sha)
    destination.write_bytes(body + b"\n")
    assert not preserves_generated_index(tmp_path, "rules/index.yaml", original_sha)
