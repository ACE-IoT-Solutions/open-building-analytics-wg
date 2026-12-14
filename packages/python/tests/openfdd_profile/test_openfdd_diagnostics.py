"""Six hand diagnostic controls frozen before additive capture implementation."""

from pathlib import Path
import json
import os
import pandas as pd
import pytest
from open_building_analytics.openfdd_profile import evaluate, evaluate_with_diagnostics

ROOT = Path(__file__).resolve().parents[4]
HAND = ROOT / "docs/evidence/source-profile-diagnostics/hand"
CORPUS = Path(os.environ.get("OBA_SOURCE_CORPUS_ROOT", ROOT))
CASES = [
    path
    for path in sorted(HAND.glob("*.json"))
    if path.name
    not in {"manifest.json", "literal-text-supplement.json", "fc4-nullable-test-supplement.json"}
]
assert len(CASES) == 6


def projection(key, diagnostics, execution):
    prefix, _, role = key.partition(".")
    if prefix == "wireInput":
        return diagnostics["wire." + role]
    if prefix == "effectiveOperand":
        return diagnostics["effective." + role]
    if prefix == "operandProvenance":
        return execution["operandProvenance"][role]
    if prefix == "wireParameter":
        return execution["wireParameters"][role]["value"]
    if prefix in {"confirmationLiteral", "parameterLiteral"}:
        value = (
            execution["confirmationThreshold"]
            if prefix == "confirmationLiteral"
            else execution["wireParameters"][role]
        )
        return dict(text=value["literalText"], kind=value["literalKind"])
    if key in execution["suppression"]:
        return execution["suppression"][key]
    return execution[key] if key in execution else diagnostics[key]


@pytest.mark.parametrize("path", CASES, ids=[path.stem for path in CASES])
def test_frozen_hand_execution_evidence(path):
    case = json.loads(path.read_text())
    card = json.loads((CORPUS / "rules/openfdd" / case["rule"] / "card.yaml").read_text())
    frame = pd.DataFrame(case["columns"], index=case["timestamps"])
    actual = evaluate_with_diagnostics(card, frame, case["params"])
    assert {
        key: actual[key] for key in ["profileId", "raw", "confirmed", "summary", "sourceSummary"]
    } == evaluate(card, frame, case["params"])
    for key, expected in case["assertions"].items():
        assert projection(key, actual["diagnostics"], actual["sourceExecution"]) == expected, key
    assert all(
        value is None or type(value) is float
        for series in actual["diagnostics"].values()
        for value in series
    )
    execution = actual["sourceExecution"]
    assert execution["clockMicroseconds"][0] == "1767225600000000"
    assert len(execution["clockUnixSecondsFloat64Hex"]) == len(frame)
    assert all(len(token) == 16 for token in execution["clockUnixSecondsFloat64Hex"])
    assert execution["adapterId"] == "oba-si-to-openfdd-16b34032-v1"


def test_frozen_literal_text_supplement():
    from open_building_analytics.openfdd_profile._codec import SqlLiteral

    supplement = json.loads((HAND / "literal-text-supplement.json").read_text())
    for case in supplement["cases"]:
        literal = SqlLiteral.from_float(case["value"])
        assert (literal.text, literal.kind) == (case["text"], case["kind"])


def test_fc4_nullable_tests_never_claim_coalesce_zero():
    case = json.loads((HAND / "fc4-clock-hour-entries-and-mode-expiry.json").read_text())
    control = json.loads((HAND / "fc4-nullable-test-supplement.json").read_text())["control"]
    for key in control["replaceColumnsWithNull"]:
        case["columns"][key] = [None] * len(case["timestamps"])
    card = json.loads((CORPUS / "rules/openfdd/fc4/card.yaml").read_text())
    output = evaluate_with_diagnostics(
        card, pd.DataFrame(case["columns"], index=case["timestamps"]), case["params"]
    )
    assert output["sourceExecution"]["operandProvenance"] == control["expectedOperandProvenance"]
    assert all(key not in output["diagnostics"] for key in control["absentEffectiveSeries"])
