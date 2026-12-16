"""Real catalog unavailability must precede payload access."""

import pytest
from open_building_analytics import ScheduleRuntimeError, evaluate_schedule_runtime


class Poison:
    def __str__(self):
        raise AssertionError("payload accessed")


@pytest.mark.parametrize("slug", ["sched-1", "sched-247", "sched-motor-offhrs", "short-cycle"])
def test_unavailable(slug):
    with pytest.raises(ScheduleRuntimeError) as error:
        evaluate_schedule_runtime("openfdd." + slug, Poison())
    assert error.value.kind == "not_implemented"


def test_unknown():
    with pytest.raises(ScheduleRuntimeError) as error:
        evaluate_schedule_runtime("unknown.rule", Poison())
    assert error.value.kind == "unknown_rule"
