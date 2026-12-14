"""Contract rejection tests, independent of the native classifier implementations."""

import copy
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.validate_cards import validate as validate_cards  # noqa: E402 - repository bootstrap
from scripts.validate_classifier_fixtures import schema, validate  # noqa: E402 - repository bootstrap


def test_all_hand_authored_classifier_and_stage_fixtures_validate():
    count, errors = validate(ROOT)
    assert count == 69
    assert errors == []


@pytest.mark.parametrize("mode", ["supplied", "derived"])
def test_binding_rejects_each_actual_required_field(mode):
    name = "supplied-domain" if mode == "supplied" else "common-dynamic-endpoint"
    binding = json.loads((ROOT / f"classifiers/g36-mzvav/vectors/{name}/case.json").read_text())[
        "binding"
    ]
    validator = schema(ROOT, "operating-state-binding.schema.json")
    required = ["contractVersion", "mode", "fanProof"]
    required += (
        ["stateColumn"]
        if mode == "supplied"
        else ["topology", "heatingCoil", "coolingCoil", "damperColumn", "minimumOutdoorAirPosition"]
    )
    assert not list(validator.iter_errors(binding))
    for name in required:
        invalid = copy.deepcopy(binding)
        invalid.pop(name)
        errors = list(validator.iter_errors(invalid))
        assert errors and any(name in error.message for error in errors), name


@pytest.mark.parametrize(
    "output",
    [
        {"state": None, "assessment": "classified", "reason": None, "input": None},
        {"state": 1.5, "assessment": "classified", "reason": None, "input": None},
        {"state": 1, "assessment": "unknown", "reason": "missing_input", "input": "heat"},
        {"state": None, "assessment": "equipment_off", "reason": None, "input": None},
    ],
)
def test_classifier_output_rejects_contradictory_states(output):
    assert list(schema(ROOT, "classifier-expected.schema.json").iter_errors({"rows": [output]}))


@pytest.fixture
def corpus(tmp_path):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    shutil.copytree(ROOT / "classifiers", tmp_path / "classifiers")
    return tmp_path


@pytest.mark.parametrize(
    "mutation", ["row-count", "binding", "source", "stage-duration", "hole-count"]
)
def test_fixture_validator_rejects_corrupt_authored_evidence(corpus, mutation):
    directory = corpus / "classifiers/g36-mzvav"
    target = directory / "vectors/common-all-states"
    if mutation in {"stage-duration", "hole-count"}:
        target = directory / "stages/current-null-past-mean-known"
    filename = "case.json" if mutation in {"binding", "source"} else "expected.json"
    path = target / filename
    data = json.loads(path.read_text())
    if mutation == "row-count":
        data["rows"].pop()
    elif mutation == "binding":
        data["binding"]["fanProof"].pop("threshold")
    elif mutation == "source":
        data["basis"]["sources"] = ["invented-source"]
    elif mutation == "stage-duration":
        data["summary"]["coveredSeconds"] = data["summary"]["activeSeconds"] + 1
    else:
        data["diagnostics"]["averagedTemperature"].pop()
    path.write_text(json.dumps(data))
    assert validate(corpus)[1]


@pytest.fixture
def gated_card_root(tmp_path):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    shutil.copytree(ROOT / "rules/g36.mzvav/fc04", tmp_path / "rules/g36.mzvav/fc04")
    path = tmp_path / "rules/g36.mzvav/fc04/card.yaml"
    card = json.loads(path.read_text())
    card["pipeline"]["operatingStateGate"] = {
        "role": "operating_state",
        "allowedStates": [1, 2, 3, 4, 5],
    }
    card["pipeline"]["smoothing"] = {"windows": []}
    path.write_text(json.dumps(card))
    return tmp_path, path


def test_opt_in_gate_accepts_empty_measurement_window_set(gated_card_root):
    root, _ = gated_card_root
    assert validate_cards(root)[1] == []


@pytest.mark.parametrize("mutation", ["role", "domain", "states", "window-role", "window-param"])
def test_gate_references_cannot_drift_from_card(gated_card_root, mutation):
    root, path = gated_card_root
    card = json.loads(path.read_text())
    gate = card["pipeline"]["operatingStateGate"]
    if mutation == "role":
        gate["role"] = "undeclared"
    elif mutation == "domain":
        gate["role"] = "supply_fan_operating_status"
    elif mutation == "states":
        gate["allowedStates"] = [1]
    else:
        card["pipeline"]["smoothing"]["windows"] = [
            {
                "role": "missing" if mutation == "window-role" else "operating_state",
                "secondsParameter": "missing" if mutation == "window-param" else "windowSeconds",
            }
        ]
    path.write_text(json.dumps(card))
    assert validate_cards(root)[1]


@pytest.mark.parametrize(
    "kind, name",
    [
        ("classifier", "vectors/common-all-states"),
        ("state-gate", "stages/current-null-past-mean-known"),
    ],
)
def test_fixture_schemas_reject_each_required_root_field(kind, name):
    definition = json.loads((ROOT / f"spec/{kind}-case.schema.json").read_text())
    case = json.loads((ROOT / f"classifiers/g36-mzvav/{name}/case.json").read_text())
    validator = schema(ROOT, f"{kind}-case.schema.json")
    for field in definition["required"]:
        invalid = copy.deepcopy(case)
        invalid.pop(field)
        assert any(field in error.message for error in validator.iter_errors(invalid)), field


def test_fixture_cli_rejects_corrupt_expected_cardinality(corpus):
    import subprocess

    path = corpus / "classifiers/g36-mzvav/vectors/common-all-states/expected.json"
    expected = json.loads(path.read_text())
    expected["rows"].pop()
    path.write_text(json.dumps(expected))
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/validate_classifier_fixtures.py"),
            "--root",
            str(corpus),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "output row cardinality" in result.stdout


@pytest.fixture
def independent_card_root(tmp_path):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    shutil.copytree(ROOT / "rules/g36.mzvav/fc01", tmp_path / "rules/g36.mzvav/fc01")
    path = tmp_path / "rules/g36.mzvav/fc01/card.yaml"
    card = json.loads(path.read_text())
    card["pipeline"]["smoothing"] = {
        "windows": [
            {"role": "discharge_air_static_pressure", "secondsParameter": "smoothingSeconds"}
        ]
    }
    assert "operatingStateGate" not in card["pipeline"]
    assert "operating_state" not in {item["name"] for item in card["roles"]["required"]}
    path.write_text(json.dumps(card))
    return tmp_path, path


def test_independent_windows_without_state_role_or_gate_are_valid(independent_card_root):
    root, _ = independent_card_root
    assert validate_cards(root)[1] == []


@pytest.mark.parametrize("mutation", ["role", "parameter", "duplicate", "unit"])
def test_ungated_independent_window_references_are_still_checked(independent_card_root, mutation):
    root, path = independent_card_root
    card = json.loads(path.read_text())
    windows = card["pipeline"]["smoothing"]["windows"]
    if mutation == "role":
        windows[0]["role"] = "undeclared"
    elif mutation == "parameter":
        windows[0]["secondsParameter"] = "undeclared"
    elif mutation == "duplicate":
        windows.append(copy.deepcopy(windows[0]))
    else:
        windows[0]["secondsParameter"] = "pressureError"
    path.write_text(json.dumps(card))
    assert validate_cards(root)[1]


def test_state_gate_still_requires_independent_window_shape(gated_card_root):
    root, path = gated_card_root
    card = json.loads(path.read_text())
    card["pipeline"]["smoothing"] = {"roles": [], "secondsParameter": None}
    path.write_text(json.dumps(card))
    assert validate_cards(root)[1]


@pytest.mark.parametrize("states", [[], [6]])
def test_optional_stage_states_remain_nonempty_and_in_domain_when_present(states):
    case = json.loads(
        (
            ROOT / "classifiers/g36-mzvav/stages/independent-windows-without-state/case.json"
        ).read_text()
    )
    validator = schema(ROOT, "state-gate-case.schema.json")
    assert not list(validator.iter_errors(case))
    case["allowedStates"] = states
    assert list(validator.iter_errors(case))
