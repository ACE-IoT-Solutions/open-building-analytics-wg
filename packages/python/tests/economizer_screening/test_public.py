"""Public availability and metadata integrity, independent of numerical goldens."""

from copy import deepcopy

import pytest

from open_building_analytics.economizer_screening import EconomizerError, evaluate_exact
from open_building_analytics.economizer_screening import public


class Poison:
    def __getattribute__(self, name):
        raise AssertionError(f"Caller input touched: {name}")

    def __iter__(self):
        raise AssertionError("Caller input iterated")


def synthetic_card(rule_id):
    entry = next(row for row in public._registry()["rules"] if row["cardId"] == rule_id)
    return {
        "id": rule_id,
        "family": "openfdd",
        "specVersion": "0.4.0",
        "pipeline": {
            "economizerScreening": {
                "profileId": public.PROFILE,
                "sourceId": entry["sourceId"],
                "pollSecondsParameter": "pollSeconds",
            }
        },
        "roles": deepcopy(entry["roles"]),
        "parameters": deepcopy(entry["parameters"]),
        "logic": {"kind": "procedural", "steps": deepcopy(entry["steps"])},
        "implementations": {"python": {"status": "implemented"}},
    }


@pytest.mark.parametrize("rule_id", [f"openfdd.econ-{n}" for n in range(1, 7)])
@pytest.mark.parametrize("status", ["not_implemented", False, 0, "", None])
def test_availability_precedes_every_caller_argument(monkeypatch, rule_id, status):
    card = synthetic_card(rule_id)
    card["implementations"]["python"]["status"] = status
    monkeypatch.setattr(public, "describe", lambda _: card)
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate_exact(rule_id, Poison(), Poison(), economizer_binding=Poison(), weather=Poison())


@pytest.mark.parametrize("rule_id", [False, 0, "", [], {}, "absent.rule"])
def test_unknown_id_does_not_touch_data(rule_id):
    with pytest.raises(EconomizerError) as error:
        evaluate_exact(rule_id, Poison(), Poison(), economizer_binding=Poison(), weather=Poison())
    assert error.value.code == "unknown_rule" and error.value.path == "/ruleId"


@pytest.mark.parametrize(
    "field", ["id", "family", "specVersion", "pipeline", "roles", "parameters", "logic"]
)
def test_card_integrity_precedes_parameters_and_input(monkeypatch, field):
    card = synthetic_card("openfdd.econ-2")
    card[field] = {"changed": True}
    monkeypatch.setattr(public, "describe", lambda _: card)
    with pytest.raises(EconomizerError) as error:
        evaluate_exact(
            "openfdd.econ-2", Poison(), False, economizer_binding=Poison(), weather=Poison()
        )
    assert error.value.code == "invalid_configuration"
    assert error.value.path == "/card/" + field


@pytest.mark.parametrize("params", [False, 0, "", [], {"confirmationSeconds": True}])
def test_parameters_precede_binding_and_input(monkeypatch, params):
    monkeypatch.setattr(public, "describe", lambda _: synthetic_card("openfdd.econ-2"))
    with pytest.raises(EconomizerError) as error:
        evaluate_exact("openfdd.econ-2", Poison(), params, economizer_binding=Poison())
    assert error.value.code == "invalid_parameter"


def test_binding_precedes_input(monkeypatch):
    monkeypatch.setattr(public, "describe", lambda _: synthetic_card("openfdd.econ-2"))
    with pytest.raises(EconomizerError) as error:
        evaluate_exact("openfdd.econ-2", Poison(), {}, economizer_binding={})
    assert error.value.code == "invalid_binding"


@pytest.mark.parametrize(
    "rule_id",
    ["g36.mzvav.fc01", "openfdd.fc1", "apar.r01", "aircx.air.high-duct-pressure", "vpacc.airflow"],
)
def test_foreign_available_rule_is_outside_this_profile_before_data(rule_id):
    with pytest.raises(EconomizerError) as error:
        evaluate_exact(rule_id, Poison(), Poison(), economizer_binding=Poison(), weather=Poison())
    assert (error.value.code, error.value.path) == ("unknown_rule", "/ruleId")


def test_foreign_unavailable_rule_retains_availability_priority():
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate_exact("g36.fcu.fc01", Poison(), Poison(), economizer_binding=Poison())
