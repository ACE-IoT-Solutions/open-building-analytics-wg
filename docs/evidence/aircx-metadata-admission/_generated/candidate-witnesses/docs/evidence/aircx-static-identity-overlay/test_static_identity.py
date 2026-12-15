"""Literal static configuration controls; never evaluates an FDD condition."""

from copy import deepcopy
import json
from pathlib import Path
import sys

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "aircx-condition-cases/tools"))
from aircx_static import inspect_request, validate_binding, cohorts  # noqa: E402
from aircx_clock import ContractError  # noqa: E402

CASE = json.loads(
    (ROOT / "aircx-hand-corpus/cases/air-low-sat-fault/case.json").read_text()
)
CONTROLS = json.loads((HERE / "hand-controls.json").read_text())


def binding_for(control):
    binding = deepcopy(CASE["binding"])
    binding["identityColumn"] = control["identityColumn"]
    if control["target"] == "proof":
        member = binding["proof"]["cohort"]["members"][0]
    elif control["target"] == "mean":
        member = binding["cohorts"]["supplyTemperature"]["members"][0]
    else:
        name, unit = (
            ("supplyTemperatureTarget", "°C")
            if control["target"] == "target"
            else ("ductPressureTarget", "Pa")
        )
        binding["optionalTargets"][name] = {
            "cohortId": "target",
            "unit": unit,
            "members": [
                {
                    "memberId": "target.1",
                    "equipmentId": "AHU-A",
                    "column": "target",
                    "provenance": "Explicit synthetic commissioned target",
                }
            ],
            "scopeProvenance": "Static type contradiction control only",
        }
        member = binding["optionalTargets"][name]["members"][0]
    member["column"] = binding["identityColumn"]
    return binding


@pytest.mark.parametrize("control", CONTROLS["negatives"], ids=lambda c: c["id"])
def test_reserved_identity_is_never_numeric_member_even_empty(control):
    binding = binding_for(control)
    with pytest.raises(ContractError) as caught:
        inspect_request(CASE["conditionId"], binding, {"columns": [], "rows": []})
    assert (caught.value.code, caught.value.path) == (control["code"], control["path"])


def test_explicit_cross_device_owner_is_not_forced_equal_aggregate():
    binding = deepcopy(CASE["binding"])
    member = binding["cohorts"]["supplyTemperature"]["members"][0]
    member["equipmentId"] = "sensor-B"
    member["provenance"] = (
        "Explicit commissioned sensor-B relationship to aggregate AHU-A"
    )
    columns = {binding["identityColumn"]}
    for _, cohort in cohorts(binding):
        columns.update(m["column"] for m in cohort["members"])
    result = inspect_request(
        CASE["conditionId"], binding, {"columns": sorted(columns), "rows": []}
    )
    assert result["inputCount"] == 0


def test_unrelated_unknown_key_error_pointer_is_escaped():
    binding = deepcopy(CASE["binding"])
    binding["bad/~field"] = 0
    with pytest.raises(ContractError) as caught:
        validate_binding(CASE["conditionId"], binding)
    assert (caught.value.code, caught.value.path) == (
        "invalid_configuration",
        "/binding/bad~1~0field",
    )
