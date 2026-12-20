"""Metadata-only guards; no SDK, SQL or source evaluator imports."""

from copy import deepcopy
import gzip
import json
from pathlib import Path

from scripts.utility_si_schema import before_utility_si_schema
from scripts.utility_si_metadata import validate_card
from scripts.utility_si_roles import before_utility_si_roles

ROOT = Path(__file__).resolve().parents[2]


def test_exact_role_custody_preserves_all_previous_roles_and_rejects_other_edits():
    current = json.loads((ROOT / "spec/roles/oba-roles.json").read_bytes())
    from scripts.zone_comfort.inverse import before_zone_roles

    current = before_zone_roles(current)
    previous = before_utility_si_roles(current)
    added = {"utility_si_provided_energy", "utility_si_forward_power"}
    assert {**current, "roles": [r for r in current["roles"] if r["name"] not in added]} == previous
    unknown = deepcopy(current)
    unknown["roles"][0]["unit"] = "unexpected"
    assert before_utility_si_roles(unknown) == unknown


def test_exact_schema_inverse_and_unknown_mutation():
    folder = ROOT / "docs/evidence/utility-si-canonical-integration-20261218/_generated/schema"
    after = json.loads(gzip.decompress((folder / "proposed.json.gz").read_bytes()))
    before = json.loads(gzip.decompress((folder / "before.json.gz").read_bytes()))
    assert before_utility_si_schema(after) == before
    unknown = deepcopy(after)
    unknown["unknown-edit"] = True
    assert before_utility_si_schema(unknown) == unknown


def test_two_cards_have_exact_roles_and_seven_kinds():
    for slug in ("util-interval", "util-monthly"):
        assert validate_card(ROOT / ("rules/openfdd/" + slug + "/card.yaml"), ROOT) == []


def test_private_proof_does_not_promote_public_capabilities():
    for slug in ("util-interval", "util-monthly"):
        draft = ROOT / "docs/evidence/utility-si-public-admission-20261218/_generated/before"
        card = json.loads((draft / ("rules/openfdd/" + slug + "/card.yaml")).read_bytes())
        assert card["outputs"]["conformanceLevel"] == 1
        for language, entry in card["implementations"].items():
            assert entry["status"] == "not_implemented" and entry["path"] is None
            child = entry["profiles"]["oba-utility-si-pg17.12-v1"]
            assert child["status"] == "not_implemented" and child["path"] is None


def test_public_sql_admission_preserves_global_and_other_language_gaps():
    for slug in ("util-interval", "util-monthly"):
        card = json.loads((ROOT / ("rules/openfdd/" + slug + "/card.yaml")).read_bytes())
        for language, entry in card["implementations"].items():
            assert entry["status"] == "not_implemented" and entry["path"] is None
            child = entry["profiles"]["oba-utility-si-pg17.12-v1"]
            if language == "sql":
                assert child["status"] == "implemented"
                assert child["path"] == f"packages/sql/utility_si/rules/{slug}.sql"
            else:
                assert child["status"] == "not_implemented" and child["path"] is None


def test_complete_utility_cards_validate_against_real_parent_schema():
    from scripts.validate_cards import validator

    parent = validator("rule-card.schema.json", root=ROOT)
    for slug in ("util-interval", "util-monthly"):
        card = json.loads((ROOT / ("rules/openfdd/" + slug + "/card.yaml")).read_bytes())
        assert list(parent.iter_errors(card)) == []
        missing = deepcopy(card)
        del missing["outputs"]["coverageName"]
        assert list(parent.iter_errors(missing))
        unknown = deepcopy(card)
        unknown["outputs"]["unreviewed"] = True
        assert list(parent.iter_errors(unknown))
        wrong_level = deepcopy(card)
        wrong_level["outputs"]["conformanceLevel"] = 2
        assert list(parent.iter_errors(wrong_level))


def test_foreign_card_cannot_borrow_utility_outputs():
    from scripts.validate_cards import validator

    parent = validator("rule-card.schema.json", root=ROOT)
    utility = json.loads((ROOT / "rules/openfdd/util-interval/card.yaml").read_bytes())
    for path in sorted((ROOT / "rules").glob("*/*/card.yaml")):
        card = json.loads(path.read_bytes())
        if card["id"] in {"openfdd.util-interval", "openfdd.util-monthly"}:
            continue
        borrowed = deepcopy(card)
        borrowed["outputs"] = utility["outputs"]
        assert list(parent.iter_errors(borrowed)), card["id"]
