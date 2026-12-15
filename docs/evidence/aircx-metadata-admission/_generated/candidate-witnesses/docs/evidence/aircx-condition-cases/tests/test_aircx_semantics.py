"""Literal static admission facts, not condition verdicts or expected-array generation."""

from copy import deepcopy
import importlib.util
from pathlib import Path
import sys
from typing import Any

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "tools"))
from aircx_clock import ContractError  # noqa: E402
from aircx_types import InputTable  # noqa: E402
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import (  # noqa: E402
    CONDITIONS,
    PROPOSAL,
    cohorts,
    validate_binding,
    validate_override_shape,
    validate_table,
)

spec = importlib.util.spec_from_file_location(
    "shape_fixture_only", PROPOSAL / "check_proposal.py"
)
assert spec is not None and spec.loader is not None
fixture_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture_module)
TZIF = Path("/tmp/oba-aircx-calendar-source-20261214/compiled")


def fixture(condition_id="aircx.air.low-sat") -> tuple[dict[str, Any], InputTable]:
    binding = fixture_module.binding(CONDITIONS[condition_id])
    names = {binding["identityColumn"]}
    for _, cohort in cohorts(binding):
        names.update(member["column"] for member in cohort["members"])
    columns = sorted(names)
    values = {
        name: "AHU-A" if name == binding["identityColumn"] else 0 for name in columns
    }
    table: InputTable = {
        "columns": columns,
        "rows": [
            {"epochMicroseconds": "0", "values": dict(values)},
            {"epochMicroseconds": "300000000", "values": dict(values)},
        ],
    }
    return binding, table


def refusal(code, path, function, *args, **kwargs):
    with pytest.raises(ContractError) as caught:
        function(*args, **kwargs)
    assert (caught.value.code, caught.value.path) == (code, path)


@pytest.mark.parametrize("condition_id", sorted(CONDITIONS))
def test_all17_full_parent_static_bindings_and_clocks(condition_id):
    binding, table = fixture(condition_id)
    condition, zone = validate_binding(condition_id, binding, pinned_timezones=TZIF)
    result = resolve_parameters(condition, binding, {})
    assert result["canonical"] and result["wire"] and result["evidence"]
    assert validate_table(condition, binding, table, zone)["ticks"] == [
        "0",
        "300000000",
    ]
    # No detector, mean, latch or Boolean assessment is evaluated by these helpers.


@pytest.mark.parametrize("condition_id", sorted(CONDITIONS))
def test_every_required_bound_table_column_missing_is_structural_refusal(condition_id):
    binding, table = fixture(condition_id)
    condition, zone = validate_binding(condition_id, binding, pinned_timezones=TZIF)
    for name in table["columns"]:
        missing = deepcopy(table)
        missing["columns"].remove(name)
        for row in missing["rows"]:
            del row["values"][name]
        refusal(
            "missing_column",
            "/input/columns/" + name,
            validate_table,
            condition,
            binding,
            missing,
            zone,
        )


def test_condition_group_and_policy_are_not_mutable_runtime_choices():
    binding, _ = fixture()
    binding["groupId"] = "hot-water"
    refusal(
        "condition_group_mismatch",
        "/binding/groupId",
        validate_binding,
        "aircx.air.low-sat",
        binding,
    )
    binding, _ = fixture()
    binding["conditionId"] = "aircx.air.high-sat"
    refusal(
        "condition_group_mismatch",
        "/binding/conditionId",
        validate_binding,
        "aircx.air.low-sat",
        binding,
    )
    binding, _ = fixture()
    binding["profileId"] = "not-the-reviewed-profile"
    refusal(
        "unsupported_profile",
        "/binding/profileId",
        validate_binding,
        "aircx.air.low-sat",
        binding,
    )


def test_unknown_fields_and_escaped_keys_refuse_before_input():
    binding, _ = fixture()
    binding["a/b~c"] = 1
    refusal(
        "invalid_configuration",
        "/binding/a~1b~0c",
        validate_binding,
        "aircx.air.low-sat",
        binding,
    )


def test_fixed_cohort_and_member_identity_no_duplicates_or_unit_conflicts():
    binding, _ = fixture()
    binding["cohorts"]["supplyTemperature"]["cohortId"] = "proof"
    refusal(
        "invalid_configuration",
        "/binding/cohorts/supplyTemperature/cohortId",
        validate_binding,
        "aircx.air.low-sat",
        binding,
    )
    binding, _ = fixture()
    members = binding["cohorts"]["supplyTemperature"]["members"]
    members.append(dict(members[0], memberId="second"))
    refusal(
        "invalid_configuration",
        "/binding/cohorts/supplyTemperature/members/1/column",
        validate_binding,
        "aircx.air.low-sat",
        binding,
    )
    binding, _ = fixture()
    binding["cohorts"]["ductPressure"]["members"][0]["column"] = "supply"
    refusal(
        "invalid_configuration",
        "/binding/cohorts/supplyTemperature/members/0/column",
        validate_binding,
        "aircx.air.low-sat",
        binding,
    )


def test_hw_outdoor_binding_required_only_by_dp_leaf():
    condition_id = "aircx.hw.high-loop-pressure"
    binding, _ = fixture(condition_id)
    del binding["cohorts"]["outdoorTemperature"]
    refusal(
        "invalid_configuration",
        "/binding/cohorts/outdoorTemperature",
        validate_binding,
        condition_id,
        binding,
    )
    other, _ = fixture("aircx.hw.high-supply-water-temperature")
    assert "outdoorTemperature" not in other["cohorts"]
    validate_binding("aircx.hw.high-supply-water-temperature", other)


@pytest.mark.parametrize(
    "field",
    [
        "maximumObservedGapSeconds",
        "airStartupSeconds",
        "airWarmupSeconds",
        "sensorQualificationFreshnessSeconds",
        "positiveQualificationSeconds",
    ],
)
def test_fixed_v1_temporal_policy_is_not_an_override_channel(field):
    binding, _ = fixture()
    condition, _ = validate_binding("aircx.air.low-sat", binding)
    refusal(
        "invalid_configuration",
        "/parameters/" + field,
        validate_override_shape,
        condition,
        binding,
        {field: 1},
    )


@pytest.mark.parametrize(
    "value", [True, "900", float("nan"), float("inf"), 10**400, 0, -1]
)
def test_duration_override_typed_finite_positive(value):
    binding, _ = fixture()
    condition, _ = validate_binding("aircx.air.low-sat", binding)
    refusal(
        "invalid_configuration",
        "/parameters/analysisWindowSeconds",
        resolve_parameters,
        condition,
        binding,
        {"analysisWindowSeconds": value},
    )


def test_binding_conditional_parameters_are_functional_only():
    binding, _ = fixture()
    condition, _ = validate_binding("aircx.air.low-sat", binding)
    refusal(
        "invalid_configuration",
        "/parameters/operationSpeedThreshold",
        resolve_parameters,
        condition,
        binding,
        {"operationSpeedThreshold": 10},
    )
    binding["proof"]["kind"], binding["proof"]["cohort"]["unit"] = "mean-speed", "%"
    condition, _ = validate_binding("aircx.air.low-sat", binding)
    assert (
        resolve_parameters(condition, binding, {"operationSpeedThreshold": 10})["wire"][
            "operationSpeedThreshold"
        ]
        == 10
    )
    refusal(
        "invalid_configuration",
        "/parameters/trackingAllowance",
        resolve_parameters,
        condition,
        binding,
        {"trackingAllowance": 10},
    )
    binding["optionalTargets"]["supplyTemperatureTarget"] = fixture_module.cohort(
        "supply-target", "°C"
    )
    condition, _ = validate_binding("aircx.air.low-sat", binding)
    assert (
        resolve_parameters(condition, binding, {"trackingAllowance": 10})["wire"][
            "trackingAllowance"
        ]
        == 10
    )


def test_high_limit_has_no_invented_ordering_against_global_oat_envelope():
    condition_id = "aircx.econ.insufficient-economizing"
    binding, _ = fixture(condition_id)
    condition, _ = validate_binding(condition_id, binding)
    refusal(
        "invalid_configuration",
        "/parameters/fixedHighLimitTemperature",
        resolve_parameters,
        condition,
        binding,
        {"fixedHighLimitTemperature": 1000},
    )
    binding["economizerMethod"] = "fixed-high-limit"
    condition, _ = validate_binding(condition_id, binding)
    assert (
        resolve_parameters(condition, binding, {"fixedHighLimitTemperature": 1000})[
            "wire"
        ]["fixedHighLimitTemperature"]
        == 1832
    )


def test_effective_envelope_and_window_order_are_strict():
    condition_id = "aircx.econ.insufficient-economizing"
    binding, _ = fixture(condition_id)
    condition, _ = validate_binding(condition_id, binding)
    refusal(
        "invalid_configuration",
        "/parameters/maximumOutdoorTemperature",
        resolve_parameters,
        condition,
        binding,
        {"minimumOutdoorTemperature": 30, "maximumOutdoorTemperature": 20},
    )
    refusal(
        "invalid_configuration",
        "/parameters/mixingMaximumSpanSeconds",
        resolve_parameters,
        condition,
        binding,
        {"mixingWindowSeconds": 400, "mixingMaximumSpanSeconds": 300},
    )
    refusal(
        "invalid_configuration",
        "/parameters/analysisWindowSeconds",
        resolve_parameters,
        condition,
        binding,
        {"analysisWindowSeconds": 1800, "maximumSpanSeconds": 1800},
    )


def test_pressure_underflow_and_signed_zero_follow_declared_ieee_result():
    condition_id = "aircx.air.no-pressure-target-reset"
    binding, _ = fixture(condition_id)
    condition, _ = validate_binding(condition_id, binding)
    for value, expected in [(5e-324, "0x0.0p+0"), (-0.0, "-0x0.0p+0")]:
        resolved = resolve_parameters(
            condition, binding, {"ductPressureResetAllowance": value}
        )
        assert resolved["evidence"]["ductPressureResetAllowance"]["wireHex"] == expected
    condition_id = "aircx.air.no-sat-target-reset"
    binding, _ = fixture(condition_id)
    condition, _ = validate_binding(condition_id, binding)
    refusal(
        "unrepresentable_static_value",
        "/parameters/satResetAllowance",
        resolve_parameters,
        condition,
        binding,
        {"satResetAllowance": float.fromhex("0x1.fffffffffffffp+1023")},
    )


def test_live_column_identity_is_never_numeric_coerced_or_dropped():
    binding, table = fixture()
    condition, zone = validate_binding("aircx.air.low-sat", binding)
    for labels, code, index in [
        (["AHU-B", "AHU-B"], "equipment_identity_mismatch", 0),
        (["AHU-A", "AHU-B"], "mixed_equipment", 1),
    ]:
        current = deepcopy(table)
        for row, label in zip(current["rows"], labels, strict=True):
            row["values"]["equipment_id"] = label
        refusal(
            code,
            f"/input/rows/{index}/values/equipment_id",
            validate_table,
            condition,
            binding,
            current,
            zone,
        )
    binding["equipmentId"] = "1"
    for row, label in zip(table["rows"], ["1", "01"], strict=True):
        row["values"]["equipment_id"] = label
    refusal(
        "mixed_equipment",
        "/input/rows/1/values/equipment_id",
        validate_table,
        condition,
        binding,
        table,
        zone,
    )


def test_row_key_sets_and_empty_declared_table_are_explicit():
    binding, table = fixture()
    condition, zone = validate_binding("aircx.air.low-sat", binding)
    assert (
        validate_table(
            condition, binding, {"columns": table["columns"], "rows": []}, zone
        )["ticks"]
        == []
    )
    del table["rows"][0]["values"]["supply"]
    refusal(
        "invalid_shape",
        "/input/rows/0/values",
        validate_table,
        condition,
        binding,
        table,
        zone,
    )


@pytest.mark.parametrize(
    "condition_id, required",
    [("aircx.air.low-sat", False), ("aircx.air.no-sat-target-reset", True)],
)
def test_missing_midnight_has_only_required_daily_scope(condition_id, required):
    binding, table = fixture(condition_id)
    binding["reportingTimezone"] = "Pacific/Apia"
    for index, row in enumerate(table["rows"]):
        row.pop("epochMicroseconds")
        row["timestampUtc"] = f"2011-12-29T22:0{index}:00Z"
    condition, zone = validate_binding(condition_id, binding, pinned_timezones=TZIF)
    if required:
        refusal(
            "unsupported_clock",
            "/input/rows/0/timestamp",
            validate_table,
            condition,
            binding,
            table,
            zone,
        )
    else:
        assert validate_table(condition, binding, table, zone)["calendarContexts"][
            0
        ] == {"localDate": "2011-12-29"}


def test_invalid_calendar_exceptions_and_unsplit_or_overlapping_schedule():
    condition_id = "aircx.air.unoccupied-fan-operation"
    binding, _ = fixture(condition_id)
    binding["schedule"]["dateExceptions"]["2026-02-30"] = []
    refusal(
        "invalid_configuration",
        "/binding/schedule/dateExceptions/2026-02-30",
        validate_binding,
        condition_id,
        binding,
    )
    binding, _ = fixture(condition_id)
    binding["schedule"]["weekly"]["1"] = [{"startMinute": 1200, "endMinute": 60}]
    refusal(
        "invalid_configuration",
        "/binding/schedule/weekly/1/0",
        validate_binding,
        condition_id,
        binding,
    )
    binding["schedule"]["weekly"]["1"] = [
        {"startMinute": 60, "endMinute": 120},
        {"startMinute": 90, "endMinute": 180},
    ]
    refusal(
        "invalid_configuration",
        "/binding/schedule/weekly/1/1",
        validate_binding,
        condition_id,
        binding,
    )


def test_default_and_explicit_same_canonical_values_share_wire_path():
    for condition_id in sorted(CONDITIONS):
        binding, _ = fixture(condition_id)
        condition, _ = validate_binding(condition_id, binding)
        default = resolve_parameters(condition, binding, {})
        explicit = resolve_parameters(condition, binding, default["canonical"])
        assert default["wire"] == explicit["wire"]
        for name, value in default["evidence"].items():
            assert value["wireHex"] == explicit["evidence"][name]["wireHex"]
            assert not value["explicitOverride"]
            assert explicit["evidence"][name]["explicitOverride"]


def test_measurement_holes_remain_original_evidence_not_schema_or_metadata_refusal():
    binding, table = fixture()
    condition, zone = validate_binding("aircx.air.low-sat", binding)
    for value in (None, True, "unavailable", float("nan"), float("inf")):
        current = deepcopy(table)
        current["rows"][0]["values"]["supply"] = value
        assert validate_table(condition, binding, current, zone)["ticks"] == [
            "0",
            "300000000",
        ]
        assert current["rows"][0]["values"]["supply"] is value


def test_request_priority_is_static_before_input_and_context_is_not_an_assessment():
    from aircx_static import inspect_request

    binding, table = fixture()
    refusal(
        "invalid_configuration",
        "/parameters/unknown",
        inspect_request,
        "aircx.air.low-sat",
        binding,
        None,
        {"unknown": 1},
    )
    result = inspect_request("aircx.air.low-sat", binding, table)
    assert result["inputCount"] == 2
    assert not {"raw", "confirmed", "completedRecords", "summary"} & result.keys()
    condition, _ = validate_binding("aircx.air.low-sat", binding)
    condition["groupId"] = "caller-mutation"
    assert validate_binding("aircx.air.low-sat", binding)[0]["groupId"] == "airside"
