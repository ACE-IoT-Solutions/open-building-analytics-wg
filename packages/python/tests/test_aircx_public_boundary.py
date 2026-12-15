"""Availability and metadata identity precede every caller-owned AIRCx object."""

from copy import deepcopy

import pytest

from open_building_analytics import aircx


class Poison:
    def __deepcopy__(self, memo):
        raise AssertionError("unavailable input must remain untouched")


@pytest.mark.parametrize("condition", sorted(aircx.GROUPS))
def test_unavailable_before_all_caller_objects(condition, monkeypatch):
    monkeypatch.setattr(
        aircx,
        "describe",
        lambda _: {"implementations": {"python": {"status": "not_implemented"}}},
    )
    result = aircx.evaluate_condition(
        condition, Poison(), aircx_binding=Poison(), parameters=Poison()
    )
    assert result == {"error": {"code": "not_implemented", "path": "/conditionId"}}


@pytest.mark.parametrize("condition", ["absent", None, [], {}])
def test_unknown_before_all_caller_objects(condition):
    result = aircx.evaluate_condition(
        condition, Poison(), aircx_binding=Poison(), parameters=Poison()
    )
    assert result == {"error": {"code": "unknown_rule", "path": "/conditionId"}}


@pytest.mark.parametrize(
    "mutation", ["policyId", "conditionId", "groupId", "outer", "inner", "null"]
)
def test_native_card_identity_before_binding(monkeypatch, mutation):
    condition = next(iter(aircx.GROUPS))
    pipeline = {
        "aircx": {
            "policyId": aircx.PROFILE,
            "conditionId": condition,
            "groupId": aircx.GROUPS[condition],
        }
    }
    if mutation == "outer":
        pipeline["foreign"] = True
    elif mutation == "inner":
        pipeline["aircx"]["foreign"] = True
    elif mutation == "null":
        pipeline = None
    else:
        pipeline["aircx"][mutation] = "wrong"
    card = {
        "implementations": {"python": {"status": "implemented"}},
        "pipeline": pipeline,
    }
    monkeypatch.setattr(aircx, "describe", lambda _: deepcopy(card))
    result = aircx.evaluate_condition(
        condition, Poison(), aircx_binding=Poison(), parameters=Poison()
    )
    assert result == {"error": {"code": "invalid_configuration", "path": "/card/pipeline"}}


@pytest.mark.parametrize("condition", sorted(aircx.GROUPS))
def test_available_c6_generic_run_redirects_before_caller_objects(condition):
    from open_building_analytics import describe, run

    assert describe(condition)["implementations"]["python"]["status"] == "implemented"
    with pytest.raises(ValueError, match="batch_only: use evaluate_aircx"):
        run(condition, Poison(), {"unknown": Poison()})


@pytest.mark.parametrize("condition", sorted(aircx.GROUPS))
def test_generic_run_availability_still_precedes_batch_only_redirect(condition, monkeypatch):
    from open_building_analytics import engine

    monkeypatch.setattr(
        engine,
        "describe",
        lambda _: {
            "implementations": {"python": {"status": "not_implemented"}},
            "pipeline": {"aircx": {}},
        },
    )
    with pytest.raises(NotImplementedError, match="not_implemented: no native Python kernel"):
        engine.run(condition, Poison(), {"unknown": Poison()})
