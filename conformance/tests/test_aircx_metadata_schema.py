"""C6 namespace/output isolation and old metadata acceptance; no detector oracle."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "docs/evidence/aircx-current-adoption/_generated/base-rule-card.schema.json"


def card(identifier):
    return next(
        json.loads(p.read_text())
        for p in (ROOT / "rules").glob("*/*/card.yaml")
        if json.loads(p.read_text())["id"] == identifier
    )


def test_old_87_schema_preserved_after_proven_vpacc_admission_guard():
    before = json.loads(BASE.read_text())
    after = json.loads((ROOT / "spec/rule-card.schema.json").read_text())
    from conformance.tests.vpacc_admission_support import historical_schema

    from conformance.tests.reset_trim_admission_support import (
        historical_schema as before_reset_trim,
    )
    from conformance.tests.reset_trim_admission_support import IDS, prove_admission

    prove_admission(ROOT)
    after = historical_schema(before_reset_trim(after))
    assert (
        after["properties"]["pipeline"]["oneOf"][: len(before["properties"]["pipeline"]["oneOf"])]
        == before["properties"]["pipeline"]["oneOf"]
    )
    assert after["allOf"][0]["else"]["allOf"] == before["allOf"]
    assert after["allOf"][0]["else"]["properties"]["outputs"] == before["properties"]["outputs"]
    from conformance.tests.schedule_runtime_admission_support import preceding_cards

    paths = preceding_cards(ROOT, list((ROOT / "rules").glob("*/*/card.yaml")))
    cards = [json.loads(p.read_text()) for p in paths]
    old = [
        c
        for c in cards
        if c["family"] != "aircx"
        and "economizerScreening" not in c["pipeline"]
        and c["id"] not in IDS
    ]
    new = [c for c in cards if c["family"] == "aircx"]
    assert len(old) == 87 and len(new) == 17
    v = validator("rule-card.schema.json")
    assert all(v.is_valid(c) for c in old + new)


@pytest.mark.parametrize(
    "identifier",
    [
        "g36.mzvav.fc06",
        "openfdd.fc1",
        "apar.r01",
        "vpacc.airflow",
        "g36.fcu.fc01",
        "openfdd.ahu-ducthi",
    ],
)
def test_aircx_math_label_cannot_leak_into_existing_family(identifier):
    c = card(identifier)
    if not c["math"]["symbols"]:
        c["math"]["symbols"].append(
            {"symbol": "d", "meaning": "Unpermitted new label", "unit": "%"}
        )
    c["math"]["symbols"][0]["aircxOperand"] = "metric.meanDamper"
    assert not validator("rule-card.schema.json").is_valid(c)


@pytest.mark.parametrize("location", ["expression", "eligibility"])
def test_aircx_is_not_an_executable_expression_leaf(location):
    c = card("g36.mzvav.fc06")
    expression = {"op": "gt", "args": [{"aircxOperand": "metric.meanDamper"}, {"constant": 0}]}
    if location == "expression":
        c["logic"] = {"kind": "expression", "expression": expression}
    else:
        c["pipeline"]["inputEligibility"] = expression
    assert not validator("rule-card.schema.json").is_valid(c)


@pytest.mark.parametrize(
    "change",
    ["family", "status", "pipeline-extra", "legacy-output", "source-symbol", "native-promotion"],
)
def test_aircx_branch_is_explicit_with_exact_native_paths(change):
    c = card("aircx.air.low-sat")
    if change == "family":
        c["family"] = "g36.mzvav"
    elif change == "status":
        c["status"] = "verified"
    elif change == "pipeline-extra":
        c["pipeline"]["smoothing"] = {}
    elif change == "legacy-output":
        c["outputs"] = {"series": [], "summary": []}
    elif change == "source-symbol":
        c["math"]["symbols"][0]["sourceOperand"] = "meanDamper"
    else:
        c["implementations"]["rust"].update(status="implemented", path="invented.rs")
    assert not validator("rule-card.schema.json").is_valid(c)


def test_c6_results_are_separate_from_canonical_and_source_summaries():
    original = next((ROOT / "rules/aircx").glob("*/vectors/*/expected.json"))
    envelope = json.loads(original.read_text())["envelope"]
    v = validator("aircx-completed-output.schema.json")
    assert v.is_valid(envelope)
    for key, value in [("raw", []), ("confirmed", []), ("summary", {}), ("sourceSummary", {})]:
        mutated = deepcopy(envelope)
        mutated[key] = value
        assert not v.is_valid(mutated)


def test_schema_adapters_change_only_identity_and_resource_names():
    names = {
        "binding": "aircx-binding",
        "case": "aircx-vector-case",
        "expected": "aircx-vector-expected",
        "output": "aircx-completed-output",
        "input": "aircx-input",
        "error": "aircx-error",
        "parameters": "aircx-parameters",
    }
    for old, new in names.items():
        source = (ROOT / "spec/aircx/schemas" / f"{old}.schema.json").read_text()
        for key, value in names.items():
            source = source.replace(key + ".schema.json", value + ".schema.json")
        expected = json.loads(source)
        adapted = json.loads((ROOT / "spec" / f"{new}.schema.json").read_text())
        adapted.pop("$id")
        assert (
            adapted["title"]
            == expected["title"]
            .replace("proposal", "contract")
            .replace("nonlive", "")
            .replace("NONLIVE", "")
            .strip()
        )
        adapted["title"] = expected["title"]
        adapted["description"] = expected.get("description")
        if "description" not in expected:
            adapted.pop("description")
        assert adapted == expected


@pytest.mark.parametrize("language", ["python", "rust", "sql", "r", "axon", "cdl"])
def test_c6_only_exact_python_and_rust_completed_api_paths_can_be_native(language):
    c = card("aircx.air.low-sat")
    entry = c["implementations"][language]
    if language in {"python", "rust"}:
        assert validator("rule-card.schema.json").is_valid(c)
        entry["path"] += ".foreign"
    else:
        entry.update(status="implemented", path="pretend.py")
    assert not validator("rule-card.schema.json").is_valid(c)
