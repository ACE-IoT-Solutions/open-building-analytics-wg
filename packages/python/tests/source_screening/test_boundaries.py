"""Typed transport/configuration controls; no new fault-output oracle."""

from copy import deepcopy
import math
import numpy as np
import pandas as pd
import pytest
from open_building_analytics.source_screening import ScreeningError, evaluate_candidate
from open_building_analytics.source_screening.contracts import binding, definition, parameters
from open_building_analytics.source_screening.frame import csv_frame, normalize
from .test_candidate import fixture, load


def example():
    return load(fixture("ahu-ducthi"))


@pytest.mark.parametrize(
    "value",
    [
        True,
        "1",
        None,
        float("inf"),
        float("nan"),
        10**400,
        -1,
        3601,
        float.fromhex("0x0.0000000000001p-1022"),
    ],
)
def test_confirmation_invalid(value):
    with pytest.raises(ScreeningError) as error:
        parameters(definition("openfdd.cmd-1"), {"confirmationSeconds": value})
    assert error.value.code == "invalid_parameter"
    assert error.value.path == "/params/confirmationSeconds"


@pytest.mark.parametrize(
    "slug", ["ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"]
)
def test_all_declared_bounds_and_unknown_parameter(slug):
    rule = definition("openfdd." + slug)
    for entry in rule["parameters"]:
        for bound in ("min", "max"):
            parameters(rule, {entry["name"]: entry[bound]})
        for value in (
            math.nextafter(float(entry["min"]), -math.inf),
            math.nextafter(float(entry["max"]), math.inf),
        ):
            with pytest.raises(ScreeningError, match="bounds"):
                parameters(rule, {entry["name"]: value})
    with pytest.raises(ScreeningError) as error:
        parameters(rule, {"invented": 1})
    assert error.value.code == "invalid_parameter"
    assert error.value.path == "/params/invented"


@pytest.mark.parametrize(
    "mutation",
    [
        "absent",
        "missing_required",
        "alias",
        "extra_role",
        "empty_provenance",
        "extra_binding_field",
        "nonstr_column",
    ],
)
def test_explicit_binding_refusals(mutation):
    case, params, frame = example()
    bound = deepcopy(case["binding"])
    if mutation == "absent":
        bound = None
    elif mutation == "missing_required":
        del bound["sourceRoleColumns"]["discharge_air_static_pressure"]
    elif mutation == "alias":
        bound["sourceRoleColumns"]["discharge_air_static_pressure"] = "P"
    elif mutation == "extra_role":
        bound["sourceRoleColumns"]["invented"] = "invented"
    elif mutation == "empty_provenance":
        bound["resolvedProofProvenance"] = " "
    elif mutation == "extra_binding_field":
        bound["profile"] = "different"
    else:
        bound["sourceRoleColumns"]["discharge_air_static_pressure"] = np.array([1, 2])
    with pytest.raises(ScreeningError) as error:
        evaluate_candidate(case["ruleId"], frame, params, screening_binding=bound)
    assert error.value.code == "invalid_binding"


@pytest.mark.parametrize("labels", [["AHU-six", "other", "AHU-six"], ["01"] * 3, [1] * 3])
def test_equipment_labels_are_exact_strings(labels):
    case, params, frame = example()
    frame["equipment_id"] = labels
    with pytest.raises(ScreeningError) as error:
        evaluate_candidate(case["ruleId"], frame, params, screening_binding=case["binding"])
    assert error.value.code == "invalid_input"
    assert error.value.path == "/columns/equipment_id"


@pytest.mark.parametrize(
    "ticks,code",
    [
        ([True, 60, 120], "invalid_timestamp"),
        ([float("nan"), 60, 120], "invalid_timestamp"),
        ([0, 0, 120], "invalid_timestamp"),
        ([120, 60, 0], "invalid_timestamp"),
        (
            ["2026-01-01T00:00:00.0000001Z", "2026-01-01T00:01:00Z", "2026-01-01T00:02:00Z"],
            "timestamp_precision",
        ),
        (
            ["2026-01-01T00:00:00-0500junkZ", "2026-01-01T00:01:00Z", "2026-01-01T00:02:00Z"],
            "invalid_timestamp",
        ),
        ([0, 0.0000001, 120], "timestamp_precision"),
        ([float(2**34), float(2**34 + 60), float(2**34 + 120)], "ambiguous_timestamp"),
    ],
)
def test_exact_clock_refusals(ticks, code):
    case, params, frame = example()
    frame.index = pd.Index(ticks, dtype=object)
    with pytest.raises(ScreeningError) as error:
        evaluate_candidate(case["ruleId"], frame, params, screening_binding=case["binding"])
    assert error.value.code == code


def test_optional_unmapped_data_is_not_an_inferred_binding():
    case, _, frame = example()
    rule = definition(case["ruleId"])
    bound = deepcopy(case["binding"])
    del bound["sourceRoleColumns"]["supply_fan_operating_status"]
    frame["supply_fan_operating_status"] = [0, 0, 0]
    _, rows, _ = normalize(rule, frame, binding(rule, bound))
    assert all(row["supply_fan_operating_status"] is None for row in rows)
    assert all(row["supply_fan_command"] == 1.0 for row in rows)
    del frame["supply_fan_operating_status"]
    normalize(rule, frame, binding(rule, bound))


def test_typed_cells_boolean_text_complex_and_nonfinite_are_missing():
    case, _, frame = example()
    frame["discharge_air_static_pressure"] = pd.Series(
        [True, "1", complex(1, 2)], index=frame.index, dtype=object
    )
    rule = definition(case["ruleId"])
    _, rows, _ = normalize(rule, frame, binding(rule, case["binding"]))
    assert all(row["discharge_air_static_pressure"] is None for row in rows)


def test_ascii_csv_and_exact_identity(tmp_path):
    path = tmp_path / "observations.csv"
    path.write_text(
        "timestamp_utc,equipment_id,value\n0,01,10\n60,01,1_000\n120,01,١.٢\n180,01,12\n",
        encoding="utf-8",
    )
    frame = csv_frame(path)
    assert frame["equipment_id"].tolist() == ["01"] * 4
    assert frame["value"].iloc[0] == 10.0 and frame["value"].iloc[3] == 12.0
    assert pd.isna(frame["value"].iloc[1]) and pd.isna(frame["value"].iloc[2])
    path.write_text("timestamp_utc,x\n0\n")
    with pytest.raises(ScreeningError, match="width"):
        csv_frame(path)
    path.write_text("timestamp_utc,,x\n0,1,2\n")
    with pytest.raises(ScreeningError, match="headers"):
        csv_frame(path)


def test_caller_owned_inputs_and_binding_unchanged():
    case, params, frame = example()
    original_frame, original_binding, original_params = (
        frame.copy(deep=True),
        deepcopy(case["binding"]),
        dict(params),
    )
    evaluate_candidate(case["ruleId"], frame, params, screening_binding=case["binding"])
    pd.testing.assert_frame_equal(frame, original_frame)
    assert case["binding"] == original_binding and params == original_params
