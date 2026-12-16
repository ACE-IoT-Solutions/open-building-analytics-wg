"""Actual production boundary against additive v2 hand authority."""

from copy import deepcopy
from pathlib import Path

import pytest

from conformance.unitary_szvav import IDS, cases, compare
from open_building_analytics.unitary_szvav import public

ROOT = Path(__file__).resolve().parents[3]


def unavailable(original):
    def describe(rule_id):
        card = deepcopy(original(rule_id))
        card["implementations"]["python"]["profiles"][public.TRANSPORT]["status"] = (
            "not_implemented"
        )
        return card

    return describe


def test_unavailable_profile_refuses_before_payload(monkeypatch):
    monkeypatch.setattr(public, "describe", unavailable(public.describe))
    for rule_id in IDS:
        assert public.evaluate_request(rule_id, object())["error"]["code"] == "not_implemented"


def test_full_native_hand_authority():
    records = list(cases(ROOT))
    assert len(records) == 253
    for case in records:
        assert not compare(
            public.evaluate_request(case["ruleId"], case["request"]), case["expected"]
        ), case["id"]


@pytest.mark.parametrize("value", [True, 2.0, "2", None])
def test_condition_exact_type(monkeypatch, value):
    describe = public.describe

    def bad(rule_id):
        card = describe(rule_id)
        card["pipeline"]["unitary"]["condition"] = value
        return card

    monkeypatch.setattr(public, "describe", bad)
    assert public.evaluate_request(IDS[0], object())["error"]["code"] == "invalid_configuration"


@pytest.mark.parametrize("status", [True, 1, [], {}, None])
def test_unavailable_metadata_types_precede_payload(monkeypatch, status):
    describe = public.describe

    def bad(rule_id):
        card = describe(rule_id)
        card["implementations"]["python"]["profiles"][public.TRANSPORT]["status"] = status
        return card

    monkeypatch.setattr(public, "describe", bad)
    assert public.evaluate_request(IDS[0], object())["error"]["code"] == "not_implemented"


def test_profile_does_not_activate_generic_api():
    from open_building_analytics import engine

    for rule_id in IDS:
        assert public.describe(rule_id)["implementations"]["python"]["status"] == "not_implemented"
        with pytest.raises(NotImplementedError, match="not_implemented"):
            engine.run(rule_id, object())


@pytest.mark.parametrize(
    "field,value",
    [
        ("schemaVersion", "unknown"),
        ("path", "other.py"),
        ("policyId", "other"),
        ("classifierId", "other"),
        ("stateScope", "provided-state"),
        ("authorityId", "superseded-v1"),
        ("membershipManifest", {"path": "other", "sha256": "0" * 64}),
        ("unexpected", True),
    ],
)
def test_profile_binding_refuses_before_payload(monkeypatch, field, value):
    original = public.describe

    def bad(rule_id):
        card = deepcopy(original(rule_id))
        card["implementations"]["python"]["profiles"][public.TRANSPORT][field] = value
        return card

    monkeypatch.setattr(public, "describe", bad)
    assert public.evaluate_request(IDS[0], object())["error"]["code"] == "invalid_configuration"


@pytest.mark.parametrize(
    "rule_id", ["g36.szvav.fc2", "g36.szvav.fc002", "g36.szvav.fc+2", None, True]
)
def test_profile_exact_identity_precedes_payload(rule_id):
    assert public.evaluate_request(rule_id, object())["error"]["code"] == "unknown_rule"
