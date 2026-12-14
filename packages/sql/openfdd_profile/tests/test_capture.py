"""Preimplementation hand contracts; SQL owns values and original FDD evaluation."""

import json
import pytest
from packages.sql.openfdd_profile import evaluate_with_diagnostics
from packages.sql.openfdd_profile.tests.test_boundary import ROOT

HAND = ROOT / "docs/evidence/source-profile-diagnostics/hand"
CASES = [
    p
    for p in sorted(HAND.glob("*.json"))
    if p.name
    not in {"manifest.json", "literal-text-supplement.json", "fc4-nullable-test-supplement.json"}
]


def field(key, diagnostics, evidence):
    prefix, _, name = key.partition(".")
    if prefix == "wireInput":
        return diagnostics["wire." + name]
    if prefix == "effectiveOperand":
        return diagnostics["effective." + name]
    if prefix == "operandProvenance":
        return evidence["operandProvenance"][name]
    if prefix == "wireParameter":
        return evidence["wireParameters"][name]["value"]
    if prefix in {"confirmationLiteral", "parameterLiteral"}:
        value = (
            evidence["confirmationThreshold"]
            if prefix == "confirmationLiteral"
            else evidence["wireParameters"][name]
        )
        return dict(text=value["literalText"], kind=value["literalKind"])
    if key in evidence["suppression"]:
        return evidence["suppression"][key]
    return evidence[key] if key in evidence else diagnostics[key]


@pytest.mark.parametrize("path", CASES, ids=lambda p: p.stem)
def test_six_prior_hand_capture_controls(path):
    case = json.loads(path.read_text())
    actual = evaluate_with_diagnostics(
        "openfdd." + case["rule"], case["timestamps"], case["columns"], case["params"], root=ROOT
    )
    for key, value in case["assertions"].items():
        assert field(key, actual["diagnostics"], actual["sourceExecution"]) == value, key
    assert (
        actual["sourceExecution"]["engineLocalCapturePolicy"]["id"] == "postgres-cte-projection-v1"
    )
    assert all(
        v is None or type(v) is float for series in actual["diagnostics"].values() for v in series
    )
    assert actual["diagnostics"]["rowReady"] == [None] * len(case["timestamps"])


def test_fc4_nullable_role_tests_are_not_role_coalesce():
    case = json.loads((HAND / "fc4-clock-hour-entries-and-mode-expiry.json").read_text())
    control = json.loads((HAND / "fc4-nullable-test-supplement.json").read_text())["control"]
    for key in control["replaceColumnsWithNull"]:
        case["columns"][key] = [None] * len(case["timestamps"])
    actual = evaluate_with_diagnostics(
        "openfdd.fc4", case["timestamps"], case["columns"], case["params"], root=ROOT
    )
    assert actual["sourceExecution"]["operandProvenance"] == {}
    assert all(key not in actual["diagnostics"] for key in control["absentEffectiveSeries"])


@pytest.mark.parametrize("number", [8, 10, 14, 15])
@pytest.mark.parametrize("own_fan", [0, 1])
def test_capture_cannot_force_unused_extreme_arithmetic(number, own_fan):
    """Only the extra SELECT projections differ; no new expected FDD arrays are authored."""
    from packages.sql.openfdd_profile.api import _evaluate
    from packages.sql.openfdd_profile.source import registry
    from packages.sql.openfdd_profile.transport import ProfileError

    profile = next(p for p in registry()["rules"] if p["cardId"] == f"openfdd.fc{number}")
    columns = {role: [0.0] for role in profile["requiredColumns"] + profile["optionalColumns"]}
    sensors = [role for role in columns if "temperature" in role and "setpoint" not in role]
    assert len(sensors) >= 2
    for index, sensor in enumerate(sensors):
        columns[sensor] = [1e308 if index % 2 == 0 else -1e308]
    for name in ["supply_fan_operating_status", "supply_fan_command"]:
        if name in columns:
            columns[name] = [own_fan]
    if "operating_status" in columns:
        columns["operating_status"] = [0]
    results = []
    for capture in [False, True]:
        try:
            value = _evaluate(
                profile["cardId"], ["2026-01-01T00:00:00Z"], columns, root=ROOT, capture=capture
            )
            results.append(
                {
                    key: value[key]
                    for key in ["profileId", "raw", "confirmed", "summary", "sourceSummary"]
                }
            )
        except ProfileError as failure:
            results.append({"code": failure.code, "path": failure.path})
    assert results[0] == results[1]
