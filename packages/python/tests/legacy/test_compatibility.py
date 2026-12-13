"""The restructure must preserve import paths and model identity for historical callers."""

import importlib

import pytest


def test_legacy_models_keep_identity():
    import open_building_analytics_wg
    from open_building_analytics.legacy.models import FaultCondition
    from open_building_analytics_wg.models import FaultCondition as OldFaultCondition

    assert OldFaultCondition is FaultCondition
    assert open_building_analytics_wg.FaultCondition is FaultCondition


@pytest.mark.parametrize(
    "name",
    [
        "ahu_leaking_cooling_valve",
        "ahu_sensor_bias",
        "ahu_stuck_oa_damper",
        "vav_leaking_reheat_valve",
    ],
)
def test_direct_flat_rule_imports_preserve_variants(name):
    old = importlib.import_module(f"open_building_analytics_wg.rules.{name}")
    historical = importlib.import_module(f"open_building_analytics.legacy.rules.historical.{name}")
    assert old is historical


def test_dotted_imports_expose_direct_submodules():
    import open_building_analytics_wg.models
    import open_building_analytics_wg.rules
    import open_building_analytics_wg.fault_rollup
    from open_building_analytics.legacy import models, rules, fault_rollup

    assert open_building_analytics_wg.models is models
    assert open_building_analytics_wg.rules is rules
    assert open_building_analytics_wg.fault_rollup is fault_rollup
