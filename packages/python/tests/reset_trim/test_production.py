"""Production API replay of frozen independent expectations; no card admission."""

import copy
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

from open_building_analytics import ResetTrimError, evaluate_reset_trim
from open_building_analytics.reset_trim import evaluate_request, public

FIXTURES = Path(__file__).with_name("_generated") / "fixtures"
CONTROLS = json.loads((FIXTURES / "controls.json").read_text())
TRANSPORT = json.loads((FIXTURES / "transport-controls.json").read_text())
REQUESTS = [json.loads(line) for line in (FIXTURES / "requests.jsonl").read_text().splitlines()]
EXPECTED = [json.loads(line) for line in (FIXTURES / "expectations.jsonl").read_text().splitlines()]


def capability_card(rule_id):
    """Controlled metadata only; canonical RESET/TRIM cards are not admitted."""
    return {
        "id": rule_id,
        "family": "openfdd",
        "implementations": {"python": {"status": "implemented"}},
    }


@pytest.fixture
def available(monkeypatch):
    monkeypatch.setattr(public, "describe", capability_card)


@pytest.mark.parametrize("payload,expected", zip(REQUESTS, EXPECTED, strict=True))
def test_frozen_hand_replay(available, payload, expected):
    assert evaluate_request(payload) == expected["expected"]
    if "error" in expected["expected"]:
        with pytest.raises(ResetTrimError) as caught:
            evaluate_reset_trim(payload)
        assert caught.value.envelope() == expected["expected"]
    else:
        assert evaluate_reset_trim(payload) == expected["expected"]


@pytest.mark.parametrize("control", CONTROLS, ids=lambda c: c["name"])
def test_independent_api_controls(available, control):
    request = copy.deepcopy(control["request"])
    before = copy.deepcopy(request)
    actual = evaluate_request(request)
    assert actual == control["expected"]
    assert evaluate_request(request) == actual
    assert request == before
    json.dumps(actual, allow_nan=False)
    for summary in actual.get("source_summary", []):
        assert all(value is None or type(value) is str for value in summary.values())
    for row in actual.get("timeline", []):
        assert type(row["held_seconds"]) in (int, float)
        assert type(row["streak_elapsed"]) in (int, float)


def test_frozen_transport_controls(available):
    # Run the actual package CLI with only its metadata reader replaced. This is
    # explicitly a capability fixture, not proof of installed card availability.
    script = (
        "from open_building_analytics.reset_trim import public;"
        "public.describe=lambda rule: {'id':rule,'family':'openfdd',"
        "'implementations':{'python':{'status':'implemented'}}};"
        "from open_building_analytics.reset_trim.__main__ import main;main()"
    )
    process = subprocess.run(
        [sys.executable, "-c", script],
        input="".join(control["line"] + "\n" for control in TRANSPORT),
        text=True,
        capture_output=True,
        check=True,
    )
    assert not process.stderr
    assert [json.loads(line) for line in process.stdout.splitlines()] == [
        control["expected"] for control in TRANSPORT
    ]


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, 10**1000])
@pytest.mark.parametrize("field", ["poll", "parameter", "role"])
def test_nonfinite_and_huge_owned_values(available, value, field):
    request = copy.deepcopy(REQUESTS[0])
    if field == "poll":
        request["poll_seconds"] = value
        expected = {"code": "poll", "path": "/poll_seconds"}
    elif field == "parameter":
        request["parameters"] = {"confirm_min": value}
        expected = {"code": "parameter_number", "path": "/parameters/confirm_min"}
    else:
        request["history"][0]["values"]["operating_status"] = value
        expected = {"code": "role_number", "path": "/history/0/values/operating_status"}
    assert evaluate_request(request) == {"error": expected}


@pytest.mark.parametrize("status", [None, {}, "not_implemented", "unknown", True, []])
def test_availability_precedes_poll_parameters_and_history(monkeypatch, status):
    card = capability_card("openfdd.reset-1")
    card["implementations"]["python"]["status"] = status
    monkeypatch.setattr(public, "describe", lambda _: card)
    request = copy.deepcopy(REQUESTS[0])
    request.update(poll_seconds=False, parameters=False, history=False)
    with pytest.raises(ResetTrimError) as caught:
        evaluate_reset_trim(request)
    assert caught.value.code == "not_implemented"
    assert caught.value.path == "/rule_id"


def test_absent_cards_are_unavailable(monkeypatch):
    def missing(rule):
        raise KeyError(rule)

    monkeypatch.setattr(public, "describe", missing)
    assert evaluate_request(REQUESTS[0]) == {
        "error": {"code": "not_implemented", "path": "/rule_id"}
    }


def test_actual_cli_matches_current_card_availability():
    request = copy.deepcopy(REQUESTS[0])
    process = subprocess.run(
        [sys.executable, "-m", "open_building_analytics.reset_trim"],
        input=json.dumps(request) + "\n",
        text=True,
        capture_output=True,
        check=True,
    )
    assert json.loads(process.stdout) == evaluate_request(request)
    assert not process.stderr


@pytest.mark.parametrize("field,value", [("id", "other"), ("family", "other")])
def test_enabled_wrong_card_identity_refuses(monkeypatch, field, value):
    card = capability_card("openfdd.reset-1")
    card[field] = value
    monkeypatch.setattr(public, "describe", lambda _: card)
    assert evaluate_request(REQUESTS[0]) == {
        "error": {"code": "invalid_configuration", "path": "/card"}
    }


@pytest.mark.parametrize("location", ["root", "row"])
@pytest.mark.parametrize("change", ["missing", "extra"])
def test_postfreeze_object_keyset_paths(available, location, change):
    request = copy.deepcopy(REQUESTS[0])
    target = request if location == "root" else request["history"][0]
    if change == "missing":
        target.pop("profile_id" if location == "root" else "values")
    else:
        target["extra"] = None
    assert evaluate_request(request) == {
        "error": {"code": "shape", "path": "" if location == "root" else "/history/0"}
    }


def test_generic_run_refuses_batch_before_observations():
    import open_building_analytics.engine as engine

    class Poison:
        def __getattribute__(self, name):
            raise AssertionError(f"Caller input touched: {name}")

    for rule in public.CARD_IDS.values():
        assert public.describe(rule)["implementations"]["python"]["status"] in {
            "implemented",
            "verified",
        }
        with pytest.raises(ValueError, match="batch_only: use evaluate_reset_trim"):
            engine.run(rule, Poison(), Poison())


def test_generic_run_checks_capability_before_batch_refusal(monkeypatch):
    import open_building_analytics.engine as engine

    card = capability_card("openfdd.reset-1")
    card["implementations"]["python"]["status"] = "not_implemented"
    monkeypatch.setattr(engine, "describe", lambda _: card)
    with pytest.raises(NotImplementedError, match="not_implemented"):
        engine.run("openfdd.reset-1", object(), {"invalid": object()})


def test_frozen_expectation_custody():
    pins = {
        "controls.json": "43e5a0e9817ad4476bf260f8b17fcaeebcc444149aac7bf99899399bd53ac9ac",
        "transport-controls.json": "9da696edc7281fb0ce02d3e583afa7f40ce95bb148e7c89a100dad650adc6615",
        "input-freeze.json": "110fbb8e70163f4b39b3992bcdb64e7220029c1c717b5d6906c2dbc92e062ba0",
    }
    freeze = json.loads((FIXTURES / "input-freeze.json").read_text())
    pins.update(
        {
            "requests.jsonl": freeze["requestSha256"],
            "expectations.jsonl": freeze["expectationsSha256"],
            "case-index.json": "8960a8ae05ec9c5e21a5ca11b94fc7ff6d001a777e68233a1de77fc9e609e3b5",
        }
    )
    for filename, expected in pins.items():
        assert hashlib.sha256((FIXTURES / filename).read_bytes()).hexdigest() == expected
