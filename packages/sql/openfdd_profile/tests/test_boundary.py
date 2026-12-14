"""Typed transport/refusal and SQL-projection controls, independent of predicate generation."""

from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from packages.sql.openfdd_profile import ProfileError, evaluate  # noqa: E402
from packages.sql.openfdd_profile.source import registry, render, instrument, verify_bundle  # noqa: E402
from packages.sql.openfdd_profile.transport import read_csv, csv_number  # noqa: E402


def fixture(number=1):
    path = ROOT / f"rules/openfdd/fc{number}/vectors/fault/input.csv"
    return read_csv(path)


def run(number=1, params=None, clock=None, columns=None):
    times, values = fixture(number)
    return evaluate(
        f"openfdd.fc{number}",
        times if clock is None else clock,
        values if columns is None else columns,
        params,
        root=ROOT,
    )


@pytest.mark.parametrize(
    "parameters",
    [
        False,
        [],
        {"pressureError": True},
        {"pressureError": "1"},
        {"pressureError": None},
        {"pressureError": 10**400},
        {"pressureError": float("inf")},
        {"pressureError": -1},
        {"unknown": 0},
        {"pollSeconds": 0},
        {"pollSeconds": 86401},
        {1: 2},
    ],
)
def test_bad_parameters_are_typed_refusals(parameters):
    with pytest.raises(ProfileError):
        run(params=parameters)


@pytest.mark.parametrize(
    "clock",
    [
        [False, 60, 120],
        [0, 0, 120],
        [0, -1, 120],
        ["2026-01-01T00:00:00.000000001Z", "2026-01-01T00:05:00Z", "2026-01-01T00:10:00Z"],
        [1e12, 1e12 + 1, 1e12 + 2],
        ["2026-01-01T00:00:00-0500junkZ"] * 3,
    ],
)
def test_clock_refuses_loss_of_evidence(clock):
    with pytest.raises(ProfileError):
        run(clock=clock)


def test_shapes_precede_clock_and_extra_columns_are_checked():
    times, values = fixture()
    del values["discharge_air_static_pressure"]
    with pytest.raises(ProfileError) as failure:
        run(clock=[False] * len(times), columns=values)
    assert failure.value.code == "missing_column"
    times, values = fixture()
    values["unbound_extra"] = []
    with pytest.raises(ProfileError) as failure:
        run(clock=[False] * len(times), columns=values)
    assert failure.value.code == "invalid_shape"


def test_missing_optional_proof_is_not_fabricated():
    times, values = fixture()
    for name in ["supply_fan_operating_status", "supply_fan_command", "operating_status"]:
        values.pop(name, None)
    result = run(clock=times, columns=values)
    assert result["summary"]["reason"] == "source_no_run_proof"
    assert result["sourceSummary"] == {
        "faultHours": None,
        "coveredHours": "0.0",
        "activeHours": "0.0",
        "faultPercent": None,
    }
    assert result["sourceExecution"]["faultMicroseconds"] == "0"


def test_required_wins_shape_is_not_nonnul_sensor_gate():
    times, values = fixture(2)
    values["supply_fan_command"] = [None] * len(times)
    result = run(2, {"confirmationSeconds": 0}, times, values)
    assert result["raw"] == [True, True, True]
    assert "supply_fan_command" in result["executionDiagnostics"]["wireInputs"]


def test_literal_types_and_explicit_master_keys_are_retained():
    default = run(8)
    assert default["executionDiagnostics"]["explicitWireOverrideKeys"] == []
    master = run(8, {"mixTolerance": 3, "supplyTolerance": 2, "supplyAirError": 1})
    literal = master["sourceExecution"]["effectiveSqlLiterals"]
    assert literal["EPS_MAT"] == {"text": "3", "pgType": "integer"}
    assert literal["EPS_SAT"] == {"text": "1", "pgType": "integer"}
    assert master["executionDiagnostics"]["explicitWireOverrideKeys"] == [
        "eps_sat",
        "mix_tol",
        "supply_tol",
    ]
    decimal = run(8, {"supplyAirError": 0.1, "mixedAirError": 0.2})
    assert decimal["sourceExecution"]["effectiveSqlLiterals"]["EPS_SAT"] == {
        "text": "0.1",
        "pgType": "numeric",
    }


def test_modern_epoch_microseconds_stay_exact_without_epoch_subtraction():
    times, values = fixture()
    clock = [
        "2026-01-01T00:00:00.000000Z",
        "2026-01-01T00:00:00.000001Z",
        "2026-01-01T00:00:00.000002Z",
    ]
    result = run(params={"confirmationSeconds": 0}, clock=clock, columns=values)
    assert result["raw"] == [True] * 3
    assert result["summary"]["faultSeconds"] == 0.000002
    assert result["sourceExecution"]["rowHeldMicroseconds"] == ["1", "1", "0"]
    assert result["sourceExecution"]["faultMicroseconds"] == "2"
    assert result["executionDiagnostics"]["clockMicroseconds"] == [
        "1767225600000000",
        "1767225600000001",
        "1767225600000002",
    ]


@pytest.mark.parametrize("value", ["1_000", "١.٢", "true", "0x10", "Infinity", "NaN"])
def test_csv_lexical_domain_is_portable_ascii(value):
    assert csv_number(value) is None
    assert csv_number(" 1.2e1 ") == 12


def test_float_overflow_is_refused_without_output(tmp_path):
    _times, values = fixture(10)
    values["mixed_air_temperature"] = [1e308] * len(_times)
    values["outdoor_air_intake_temperature"] = [-1e308] * len(_times)
    with pytest.raises(ProfileError) as failure:
        run(10, columns=values)
    assert failure.value.code == "source_evaluation_error"
    output = tmp_path / "refused.json"
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "packages.sql.openfdd_profile",
            "--root",
            str(ROOT),
            "--rule",
            "missing",
            "--input",
            str(ROOT / "rules/openfdd/fc1/vectors/fault/input.csv"),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert process.returncode == 2 and not output.exists()


def test_pinned_templates_unchanged_and_only_cte_passthrough_is_added():
    verify_bundle()
    for profile in registry()["rules"]:
        query, _values, literals = render(profile, {}, 300)
        projected, proof = instrument(query, literals, profile["sourceRuleId"])
        assert proof["originalCTEsPreservedExceptPassthrough"]
        original_ctes = query.split("\nSELECT\n  f.equipment_id,")[0]
        assert (
            original_ctes.replace(
                "    equipment_id,\n    held_seconds,",
                "    equipment_id,\n    timestamp_utc,\n    raw_fault,\n    held_seconds,",
            )
            in projected
        )


@pytest.mark.parametrize("labels", [["AHU-A", "AHU-B", "AHU-A"], ["01", "1", "01"]])
def test_reserved_identity_survives_csv_before_native_guard(tmp_path, labels):
    import csv

    source = ROOT / "rules/openfdd/fc1/vectors/fault/input.csv"
    with source.open(newline="") as handle:
        rows = list(csv.reader(handle))
    path = tmp_path / "equipment.csv"
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([*rows[0], "equipment_id"])
        writer.writerows([*row, labels[index]] for index, row in enumerate(rows[1:]))
    clock, columns = read_csv(path)
    assert columns["equipment_id"] == labels
    with pytest.raises(ProfileError) as failure:
        run(clock=clock, columns=columns)
    assert failure.value.code == "invalid_input"
    assert failure.value.path == "/columns/equipment_id"
