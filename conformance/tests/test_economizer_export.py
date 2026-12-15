"""Spec/rules portability plus required independent historical authority auditing."""

import csv
import hashlib
import json
from pathlib import Path
import shutil

import pytest

from scripts.economizer_custody import audit
from scripts.economizer_metadata import EVIDENCE, PROFILE
from scripts.validate_cards import validate

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def portable_export(tmp_path):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    for path in (ROOT / "rules/openfdd").glob("econ-*"):
        shutil.copytree(path, tmp_path / "rules/openfdd" / path.name)
    assert not (tmp_path / "docs").exists()
    assert not (tmp_path / ".git").exists()
    return tmp_path


def test_minimal_spec_rules_export_validates_all_six_cards(portable_export):
    cards, errors = validate(portable_export)
    assert len(cards) == 6 and errors == []


@pytest.mark.parametrize("mutation", ["step", "role", "parameter", "expected", "input"])
def test_portable_export_rejects_scientific_tampering(portable_export, mutation):
    folder = portable_export / "rules/openfdd/econ-1"
    if mutation in {"step", "role", "parameter"}:
        path = folder / "card.yaml"
        value = json.loads(path.read_text())
        if mutation == "step":
            value["logic"]["steps"][0] = "unreviewed procedure"
        elif mutation == "role":
            value["roles"]["required"][0]["unit"] = "%"
        else:
            value["parameters"][0]["default"] = 1
        path.write_text(json.dumps(value))
    elif mutation == "expected":
        path = folder / "vectors/base-fault/expected.json"
        value = json.loads(path.read_text())
        value["raw"][0] = not value["raw"][0]
        path.write_text(json.dumps(value))
    else:
        path = folder / "vectors/base-fault/input.csv"
        path.write_bytes(path.read_bytes().replace(b",AHU-01,1,4,20,", b",AHU-01,1,4,21,"))
    _, errors = validate(portable_export)
    assert errors
    if mutation in {"expected", "input"}:
        assert any("Changed immutable fixture bytes" in error for error in errors)


def test_complete_historical_authority_audit_is_required():
    assert audit(ROOT) == []


def test_portable_success_does_not_silently_claim_historical_custody(portable_export):
    assert validate(portable_export)[1] == []
    assert any("Required historical custody authority missing" in e for e in audit(portable_export))


def test_historical_audit_rejects_coordinated_fixture_and_portable_pin_changes(portable_export):
    authority = portable_export / EVIDENCE / "input-custody.json"
    authority.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / EVIDENCE / "input-custody.json", authority)
    assert audit(portable_export) == []
    path = portable_export / "rules/openfdd/econ-1/vectors/base-fault/expected.json"
    expected = json.loads(path.read_text())
    expected["raw"][0] = not expected["raw"][0]
    path.write_text(json.dumps(expected))
    pins_path = portable_export / f"spec/profiles/{PROFILE}/corpus-pins/econ-1.json"
    pins = json.loads(pins_path.read_text())
    row = next(row for row in pins["cases"] if row["id"] == "base-fault")
    row["files"]["expected.json"] = hashlib.sha256(path.read_bytes()).hexdigest()
    pins_path.write_text(json.dumps(pins))
    assert validate(portable_export)[1] == []
    errors = audit(portable_export)
    assert any("Portable pins differ from historical authority" in e for e in errors)
    assert any("Golden expectation differs from original authority" in e for e in errors)


def test_generated_sidecars_preserve_all_literal_csv_cells():
    sidecars = 0
    for index in range(1, 7):
        rule = json.loads(
            (ROOT / f"web/src/data/generated/rule-openfdd.econ-{index}.json").read_text()
        )
        for vector in rule["economizerVectors"]:
            folder = ROOT / f"rules/openfdd/econ-{index}/vectors" / vector["case"]["id"]
            weather = folder / "weather.csv"
            if weather.is_file():
                with weather.open(newline="") as stream:
                    assert vector["weather"] == list(csv.DictReader(stream))
                sidecars += 1
            else:
                assert "weather" not in vector
    assert sidecars == 137
