"""Execute frozen configuration controls with explicit historical field projection."""

from copy import deepcopy

import pandas as pd
import pytest

from open_building_analytics.apar import APARError, evaluate
from .helpers import base, document, frame

CONFIG = document("configuration-controls.json")
IDENTITY = document("identifier-clarification/controls.json")


@pytest.mark.parametrize("case", CONFIG["cases"], ids=lambda c: c["id"])
def test_frozen_configuration_controls(case):
    card, binding, params = base(1)
    params.update(CONFIG["baseParameters"])
    binding.update(
        {
            "equipmentId": "AHU-A",
            "tolerances": {"heating": 0.02, "cooling": 0.02, "mixing": 0.02},
            "mode": deepcopy(CONFIG["baseBinding"]["mode"]),
        }
    )
    for name, value in case.get("bindingPatch", {}).items():
        if name == "mode":
            binding["mode"].update(value)
        else:
            binding[name] = value
    params.update(case.get("parameterPatch", {}))
    times = case.get("timestamps", [0, 60])
    size = len(times)
    data = frame(
        pd.Index(times, dtype=object),
        [1] * size,
        [1] * size,
        hc=[50] * size,
        cc=[0] * size,
        dmp=[20] * size,
        minimum=[20] * size,
        discharge_air_temperature=[18] * size,
        mixed_air_temperature=[20] * size,
    )
    if "columnValues" in case:
        binding["equipmentId"] = case["equipmentId"]
        data["equipment_id"] = case["columnValues"]
    with pytest.raises(APARError) as error:
        evaluate(card, data, params, apar_binding=binding)
    assert error.value.code == case["expectedCode"]
    assert error.value.path == case["expectedPath"]


@pytest.mark.parametrize("case", IDENTITY["cases"], ids=lambda c: c["id"])
def test_frozen_distinct_identity_controls(case):
    card, binding, params = base(1)
    params.update({"heatingTolerance": 0.02, "coolingTolerance": 0.02, "damperTolerance": 0.02})
    binding["tolerances"] = {"heating": 0.02, "cooling": 0.02, "mixing": 0.02}
    proof = binding["mode"]["provenance"]
    proof["tolerances"] = dict(binding["tolerances"])
    if "suppliedProvenance" in case:
        binding["mode"]["provenance"] = deepcopy(case["suppliedProvenance"])
    if case["id"] == "alias-field-unavailable-v1":
        binding["equipmentAliases"] = ["alias"]
    data = frame([0], [1], [1], discharge_air_temperature=[18], mixed_air_temperature=[20])
    if case.get("expectedConfigurationAccepted"):
        evaluate(card, data, params, apar_binding=binding)
    else:
        with pytest.raises(APARError) as error:
            evaluate(card, data, params, apar_binding=binding)
        assert error.value.code == case["expectedError"]
