"""Draft metadata/custody boundaries; no fault algorithm is evaluated."""

import copy
import csv
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, cast

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.source_screening import validate_card, validate_case  # noqa: E402
from scripts.validate_cards import validator  # noqa: E402

EVIDENCE = ROOT / "docs/evidence/openfdd-ahu-screening-admission"
CUSTODY = {
    row["target"]: row
    for p in EVIDENCE.glob("projection-*.json")
    for row in json.loads(p.read_text())
}

CARDS = [
    p
    for p in ROOT.glob("rules/openfdd/*/card.yaml")
    if "sourceScreening" in json.loads(p.read_text())["pipeline"]
]


def read(path):
    return json.loads(path.read_text())


@pytest.mark.parametrize("path", CARDS, ids=lambda p: p.parent.name)
def test_card_has_only_reviewed_fixed_profile_targets(path):
    card = read(path)
    assert not list(validator("rule-card.schema.json", ROOT).iter_errors(card))
    assert not validate_card(card, ROOT)
    assert card["status"] == "draft"
    assert all(
        c["status"] == "not_implemented" and c["path"] is None
        for target, c in card["implementations"].items()
        if target not in {"python", "rust", "sql", "r"}
    )
    for target in ("python", "rust", "sql", "r"):
        assert card["implementations"][target]["status"] in {"implemented", "verified"}
        assert (ROOT / card["implementations"][target]["path"]).is_file()
    assert card["implementations"]["r"]["path"] == "packages/r/R/screening-engine.R"
    cases = [read(p) for p in path.parent.glob("vectors/*/case.json")]
    assert {"healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"} <= {
        c["kind"] for c in cases
    }


@pytest.mark.parametrize("path", CARDS, ids=lambda p: p.parent.name)
def test_success_projection_is_literal_and_binding_checked(path):
    card = read(path)
    for case_path in path.parent.glob("vectors/*/case.json"):
        custody = CUSTODY[str(case_path.parent.relative_to(ROOT))]
        for filename in ("input.csv", "expected.json", "oracle-basis.json"):
            assert (
                hashlib.sha256((case_path.parent / filename).read_bytes()).hexdigest()
                == custody["sourceFileSha256"][filename]
            )
        case, expected = read(case_path), read(case_path.parent / "expected.json")
        assert not list(validator("source-screening-case.schema.json", ROOT).iter_errors(case))
        assert not list(
            validator("source-screening-expected.schema.json", ROOT).iter_errors(expected)
        )
        with (case_path.parent / "input.csv").open() as stream:
            reader = csv.DictReader(stream)
            rows = list(reader)
            assert not validate_case(card, case, expected, reader.fieldnames or [], rows, ROOT)


@pytest.mark.parametrize(
    "mutation", ["sourceId", "family", "unit", "bounds", "roles", "steps", "capability"]
)
def test_binding_mutations_refuse(mutation):
    card = copy.deepcopy(read(CARDS[0]))
    if mutation == "sourceId":
        card["pipeline"]["sourceScreening"]["sourceRuleId"] = "FC1"
    elif mutation == "family":
        card["family"] = "apar"
    elif mutation == "unit":
        card["parameters"][0]["unit"] = "min"
    elif mutation == "bounds":
        card["parameters"][0]["max"] += 1
    elif mutation == "roles":
        card["roles"]["required"].pop()
    elif mutation == "steps":
        card["logic"]["steps"] = ["Use canonical confirmation instead"]
    else:
        card["implementations"]["rust"].update(
            status="implemented", path="packages/rust/crates/oba-rules/src/source_profile.rs"
        )
    assert validate_card(card, ROOT)


@pytest.mark.parametrize("foreign", ["profile", "apar", "vpacc"])
def test_pipeline_cannot_mix_family_policies(foreign):
    card = copy.deepcopy(read(CARDS[0]))
    card["pipeline"][foreign] = {}
    assert list(validator("rule-card.schema.json", ROOT).iter_errors(card))


def test_old_schema_contracts_isolated_after_proven_vpacc_admission_guard():
    before = read(
        ROOT / "docs/evidence/source-screening-current-admission/before/spec/rule-card.schema.json"
    )
    after = read(ROOT / "spec/rule-card.schema.json")
    from conformance.tests.vpacc_admission_support import historical_schema

    after = historical_schema(after)
    assert all(
        branch in after["properties"]["pipeline"]["oneOf"]
        for branch in before["properties"]["pipeline"]["oneOf"]
    )

    def objects(value):
        if isinstance(value, dict):
            yield value
            for child in value.values():
                yield from objects(child)
        elif isinstance(value, list):
            for child in value:
                yield from objects(child)

    # Other additive metadata namespaces may wrap the original guards intact.
    preserved = list(objects(after["allOf"]))
    assert all(clause in preserved for clause in before["allOf"])
    for name in ("logic.schema.json", "vector-case.schema.json", "vector-expected.schema.json"):
        assert (ROOT / "spec" / name).read_bytes() == (
            ROOT / "docs/evidence/source-screening-current-admission/before/spec" / name
        ).read_bytes()
    wasm = (ROOT / "packages/rust/crates/oba-wasm/src/lib.rs").read_text()
    source_bridge = wasm[wasm.index("pub fn run_source(") :]
    assert source_bridge.index("require_native(id)") < source_bridge.index("let mut input")


def test_separate_expected_shape_and_decimal_boundary():
    case = next(CARDS[0].parent.glob("vectors/*/expected.json"))
    expected = read(case)
    assert list(validator("vector-expected.schema.json", ROOT).iter_errors(expected))
    for bad in ("1.0\n", "1.0\u2028", "NaN", "Infinity", "1_000", "١.٠"):
        changed = copy.deepcopy(expected)
        changed["sourceSummary"] = {"faultHours": bad, "coveredHours": "0.0", "faultPercent": None}
        assert list(validator("source-screening-expected.schema.json", ROOT).iter_errors(changed))


def test_refusals_and_parameter_controls_remain_evidence_only():
    evidence = ROOT / "docs/evidence/openfdd-ahu-screening-admission"
    assert len(list(evidence.glob("refusal-controls/*/*/case.json"))) == 4
    assert sum(1 for card in CARDS for _ in card.parent.glob("vectors/*/case.json")) == 159
    assert (
        sum(
            len(read(p)["controls"])
            for p in (evidence / "parameter-admission-controls").glob("*.json")
            if p.name != "index.json"
        )
        == 57
    )
    original = evidence / "_generated/original-checkpoint-manifest.json"
    assert (
        hashlib.sha256(original.read_bytes()).hexdigest()
        == "155fc32c66637a625668bb60d652813a1a2b1312240c9ddc2eb4f61ba12099db"
    )


@pytest.mark.parametrize("path", CARDS, ids=lambda p: p.parent.name)
def test_public_python_refuses_before_input_or_parameters(path, monkeypatch):
    from open_building_analytics import engine

    card = copy.deepcopy(read(path))
    card["implementations"]["python"].update(status="not_implemented", path=None)
    # An explicitly unavailable target must still win before malformed caller arguments.
    monkeypatch.setattr(engine, "describe", lambda _: card)
    with pytest.raises(NotImplementedError, match="not_implemented"):
        engine.run(read(path)["id"], cast(Any, object()), {"bad": object()})


def test_screening_does_not_borrow_unknown_boolean_rows():
    expected = read(next(CARDS[0].parent.glob("vectors/fault/expected.json")))
    expected["raw"][0] = None
    assert list(validator("source-screening-expected.schema.json", ROOT).iter_errors(expected))


@pytest.mark.parametrize("bad", [None, True, "300", 0, 86401])
def test_declared_cadence_has_its_own_bounded_shape(bad):
    case = read(next(CARDS[0].parent.glob("vectors/fault/case.json")))
    case["pollSeconds"] = bad
    assert list(validator("source-screening-case.schema.json", ROOT).iter_errors(case))


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), 10**400])
def test_common_counters_refuse_nonfinite_binary64(bad):
    card = read(CARDS[0])
    parent = CARDS[0].parent / "vectors/fault"
    case, expected = read(parent / "case.json"), read(parent / "expected.json")
    expected["summary"]["faultSeconds"] = bad
    with (parent / "input.csv").open() as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        assert validate_case(card, case, expected, reader.fieldnames or [], rows, ROOT)


@pytest.mark.parametrize("path", CARDS, ids=lambda p: p.parent.name)
def test_native_card_limitations_do_not_claim_no_evaluator(path):
    card = read(path)
    assert all(
        card["implementations"][target]["status"] in {"implemented", "verified"}
        for target in ("python", "rust")
    )
    text = card["applicability"]["limitations"].lower()
    for obsolete in (
        "draft metadata only",
        "native implementations remain pending",
        "no native evaluator is available",
    ):
        assert obsolete not in text
    assert "qualified" in text and "retrospectively" in text
    assert "not sensor completeness" in text and "missing-as-false" in text
