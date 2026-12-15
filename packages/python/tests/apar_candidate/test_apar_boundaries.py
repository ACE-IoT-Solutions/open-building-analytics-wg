"""Typed API, identity, configuration and immutable-card controls."""

from copy import deepcopy
import json
import math

import pandas as pd
import pytest

from open_building_analytics import run
from open_building_analytics.apar import APARError, classify_context, evaluate
from .helpers import ROOT, base, frame


@pytest.mark.parametrize("number", range(1, 29))
def test_absent_public_capability_still_refuses_before_input(number, monkeypatch):
    from open_building_analytics import engine

    card = deepcopy(engine.describe(f"apar.r{number:02}"))
    card["implementations"]["python"]["status"] = "not_implemented"
    monkeypatch.setattr(engine, "describe", lambda rule_id: card)
    with pytest.raises(NotImplementedError, match="not_implemented"):
        run(f"apar.r{number:02}", pd.DataFrame())


@pytest.mark.parametrize(
    "path,value",
    [
        (("equipmentAliases",), ["alias"]),
        (("equipmentId",), ""),
        (("classifierId",), "oba-apar-table-v1"),
        (("topology",), "dx-only"),
        (("mode", "provenance", "policyId"), "other"),
        (("mode", "provenance", "classifierId"), "oba-apar-table-v1"),
        (("mode", "provenance", "tolerances", "mixing"), 0.02),
        (("tolerances", "heating"), True),
        (("tolerances", "cooling"), "0.125"),
        (("mode", "extra"), 1),
    ],
)
def test_static_binding_rejected_before_input(path, value):
    card, binding, params = base(1)
    owner = binding
    for key in path[:-1]:
        owner = owner[key]
    owner[path[-1]] = value
    with pytest.raises(APARError):
        evaluate(card, None, params, apar_binding=binding)


@pytest.mark.parametrize(
    "name,value",
    [
        ("unknown", 1),
        ("smoothingWeight", 0),
        ("smoothingWeight", 1.1),
        ("damperTolerance", 0.5),
        ("occupancyDelaySeconds", -1),
        ("temperatureAllowance", True),
        ("temperatureAllowance", "1"),
        ("temperatureAllowance", 10**400),
        ("temperatureAllowance", math.inf),
        ("temperatureAllowance", math.nan),
    ],
)
def test_parameter_typed_failure(name, value):
    card, binding, params = base(1)
    params[name] = value
    with pytest.raises(APARError) as error:
        evaluate(card, None, params, apar_binding=binding)
    assert error.value.path == f"/parameters/{name}"


@pytest.mark.parametrize(
    "label,code", [("AHU-B", "equipment_identity_mismatch"), ("01", "equipment_identity_mismatch")]
)
def test_uniform_wrong_hardware_is_not_unique_equipment_acceptance(label, code):
    card, binding, params = base(1)
    data = frame(
        [0, 60],
        [1, 1],
        [1, 1],
        discharge_air_temperature=[18, 18],
        mixed_air_temperature=[20, 20],
        equipment_id=[label, label],
    )
    with pytest.raises(APARError) as error:
        evaluate(card, data, params, apar_binding=binding)
    assert error.value.code == code


def test_original_numeric_looking_identity_labels_retained():
    card, binding, params = base(1)
    binding["equipmentId"] = "01"
    data = frame(
        [0, 60],
        [1, 1],
        [1, 1],
        discharge_air_temperature=[18, 18],
        mixed_air_temperature=[20, 20],
        equipment_id=["01", "1"],
    )
    with pytest.raises(APARError) as error:
        evaluate(card, data, params, apar_binding=binding)
    assert (error.value.code, error.value.path) == ("mixed_equipment", "/columns/equipment_id")


@pytest.mark.parametrize(
    "times,path",
    [
        ([0, 60, 60], "/rows/2/timestamp"),
        ([0, 60, "bad", 180, 240, 300, 360, 420, 480, 540, "bad"], "/rows/2/timestamp"),
        ([True], "/rows/0/timestamp"),
    ],
)
def test_earliest_timestamp_is_original_numeric_row_order(times, path):
    card, binding, params = base(1)
    data = frame(
        times,
        [1] * len(times),
        [1] * len(times),
        discharge_air_temperature=[18] * len(times),
        mixed_air_temperature=[20] * len(times),
    )
    with pytest.raises(APARError) as error:
        evaluate(card, data, params, apar_binding=binding)
    assert (error.value.code, error.value.path) == ("invalid_timestamp", path)


@pytest.mark.parametrize("field", ["logic", "parameters", "pipeline", "roles"])
def test_mutated_card_cannot_select_arbitrary_numerical_contract(field):
    card, binding, params = base(1)
    card[field] = {}
    with pytest.raises(APARError) as error:
        evaluate(card, None, params, apar_binding=binding)
    assert error.value.path == "/card"


def test_declared_column_absence_is_structural_not_missing_cell():
    card, binding, params = base(1)
    with pytest.raises(APARError) as error:
        evaluate(card, frame([0], [1], [1]), params, apar_binding=binding)
    assert error.value.code == "missing_column"


@pytest.mark.parametrize("value", [True, "0.02", math.nan, math.inf, -1, 0.5, 10**400])
def test_direct_classifier_rejects_invalid_static_tolerance(value):
    with pytest.raises(APARError, match="invalid_configuration"):
        classify_context(0, tolerances={"heating": value, "cooling": 0.02, "mixing": 0.02})


def test_explicit_source_bindings_and_input_ownership():
    card, binding, params = base(1)
    binding["occupancyColumn"] = "occ"
    binding["mode"] = {
        "kind": "derived",
        "heatingColumn": "heat",
        "coolingColumn": "cool",
        "mixingColumn": "mix",
        "minimumMixingCommand": {"constant": 20},
    }
    data = pd.DataFrame(
        {
            "occ": [1, 1],
            "heat": [50, 50],
            "cool": [0, 0],
            "mix": [20, 20],
            "discharge_air_temperature": [18, 18],
            "mixed_air_temperature": [20, 20],
        },
        index=pd.Index([0, 60]),
    )
    before = data.copy(deep=True), deepcopy(binding), deepcopy(params), deepcopy(card)
    actual = evaluate(card, data, params, apar_binding=binding)
    assert actual["raw"] == [True, True]
    pd.testing.assert_frame_equal(data, before[0])
    assert (binding, params, card) == before[1:]


def test_frozen_default_binary64_boundary_operand_order():
    controls = json.loads(
        (ROOT / "docs/evidence/apar-intake/boundary-addendum/operands.json").read_text()
    )
    from open_building_analytics.apar.predicates import predicate

    for case in controls["cases"]:
        h, allowance = float.fromhex(case["commandHex"]), float.fromhex(case["allowanceHex"])
        actual, _ = predicate(
            4,
            {"h": h},
            {"heatingTolerance": allowance, "coolingTolerance": 0.02, "damperTolerance": 0.02},
        )
        assert actual == case["expectedFullCommand"]
