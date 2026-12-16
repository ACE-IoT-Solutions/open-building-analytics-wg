"""Current admission and explicit unavailability preserve payload boundaries."""

from copy import deepcopy
import pytest
from open_building_analytics import ScheduleRuntimeError, describe, evaluate_schedule_runtime


class Poison:
    def __str__(self):
        raise AssertionError("payload accessed")


@pytest.mark.parametrize("slug", ["sched-1", "sched-247", "sched-motor-offhrs", "short-cycle"])
def test_current_catalog_precedes_payload_conversion(slug):
    with pytest.raises(ScheduleRuntimeError) as error:
        evaluate_schedule_runtime("openfdd." + slug, Poison())
    capability = describe("openfdd." + slug)["implementations"]["python"]
    expected = "not_implemented" if capability["status"] == "not_implemented" else "request_shape"
    assert error.value.kind == expected


@pytest.mark.parametrize("slug", ["sched-1", "sched-247", "sched-motor-offhrs", "short-cycle"])
def test_unavailable_card_precedes_payload_access(slug, monkeypatch):
    from open_building_analytics.schedule_runtime import public

    card = deepcopy(describe("openfdd." + slug))
    card["implementations"]["python"].update(status="not_implemented", path=None)
    monkeypatch.setattr(public, "describe", lambda _: card)
    with pytest.raises(ScheduleRuntimeError) as error:
        evaluate_schedule_runtime("openfdd." + slug, Poison())
    assert error.value.kind == "not_implemented"


def test_unknown():
    with pytest.raises(ScheduleRuntimeError) as error:
        evaluate_schedule_runtime("unknown.rule", Poison())
    assert error.value.kind == "unknown_rule"
