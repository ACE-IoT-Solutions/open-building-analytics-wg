"""Actual NIM refusal and explicit positive staging without payload fallback."""

import copy
import json
import subprocess
import sys
from unittest.mock import patch

import pytest
from open_building_analytics import evaluate_unitary_fcu, run
from open_building_analytics.cards import describe
from open_building_analytics.unitary_fcu import UnitaryFCUError
from open_building_analytics.unitary_fcu.public import IDS, IMPLEMENTATION, evaluate_request


class Poison:
    def __getattribute__(self, name):
        raise AssertionError("payload accessed")


def staged(rule):
    card = copy.deepcopy(describe(rule))
    card["implementations"]["python"].update(status="implemented", path=IMPLEMENTATION)
    return card


@pytest.mark.parametrize("rule", IDS)
def test_actual_nim_before_payload_and_kernel(rule):
    with patch(
        "open_building_analytics.unitary_fcu.private.evaluate_request", side_effect=AssertionError
    ):
        with pytest.raises(UnitaryFCUError) as failure:
            evaluate_unitary_fcu(rule, Poison())
    assert failure.value.code == "not_implemented"
    assert evaluate_request(rule, Poison())["error"]["path"] == "/ruleId"


def test_unknown_before_payload():
    assert evaluate_request("g36.fcu.fc99", Poison())["error"]["code"] == "unknown_rule"


@pytest.mark.parametrize("rule", IDS)
def test_staging_binding_and_generic_refusal(rule):
    card = staged(rule)
    with patch("open_building_analytics.unitary_fcu.public.describe", return_value=card):
        assert evaluate_request(rule, "{}")["error"]["path"] == "/transportId"
        card["pipeline"]["unitary"]["classifierId"] = "wrong"
        assert evaluate_request(rule, Poison())["error"]["path"] == "/card"
    with patch("open_building_analytics.engine.describe", return_value=staged(rule)):
        with pytest.raises(ValueError, match="batch_only"):
            run(rule, Poison())


@pytest.mark.parametrize("condition", [True, 1.0, 2])
def test_ordinal_kind_refuses_before_payload_and_kernel(condition):
    card = staged(IDS[0])
    card["pipeline"]["unitary"]["condition"] = condition
    with (
        patch("open_building_analytics.unitary_fcu.public.describe", return_value=card),
        patch(
            "open_building_analytics.unitary_fcu.private.evaluate_request",
            side_effect=AssertionError,
        ),
    ):
        answer = evaluate_request(IDS[0], Poison())
    assert answer["error"]["code"] == "invalid_configuration"
    assert answer["error"]["path"] == "/card"


def test_exact_integer_ordinal_admits_to_transport():
    card = staged(IDS[0])
    assert type(card["pipeline"]["unitary"]["condition"]) is int
    with patch("open_building_analytics.unitary_fcu.public.describe", return_value=card):
        assert evaluate_request(IDS[0], "{}")["error"]["path"] == "/transportId"


def test_clean_process_nim_never_imports_kernel():
    script = """
import sys
from open_building_analytics.unitary_fcu import evaluate_request
assert evaluate_request('g36.fcu.fc01', object())['error']['code']=='not_implemented'
assert 'open_building_analytics.unitary_fcu.admission' not in sys.modules
assert 'open_building_analytics.unitary_fcu.engine' not in sys.modules
"""
    subprocess.run([sys.executable, "-c", script], check=True)


def test_jsonl_cli():
    p = subprocess.run(
        [sys.executable, "-m", "open_building_analytics.unitary_fcu", IDS[0]],
        input="{}\n",
        text=True,
        capture_output=True,
        check=True,
    )
    assert json.loads(p.stdout)["error"]["code"] == "not_implemented"
