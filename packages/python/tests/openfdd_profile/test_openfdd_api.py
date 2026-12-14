"""Independent typed boundary controls; all numerical rule oracles remain frozen elsewhere."""

from pathlib import Path
import ast
import copy
import json
import os
from typing import Any
import pandas as pd
import pytest
from open_building_analytics.openfdd_profile import SourceProfileError, evaluate
from open_building_analytics.openfdd_profile.parameters import resolve
from open_building_analytics.openfdd_profile.binding import binding

ROOT = Path(os.environ.get("OBA_SOURCE_CORPUS_ROOT", Path(__file__).resolve().parents[4]))


def example(number: int = 1) -> tuple[dict[str, Any], pd.DataFrame]:
    directory = ROOT / f"rules/openfdd/fc{number}"
    card = json.loads((directory / "card.yaml").read_text())
    # Exact Python float() admission on each CSV token; no predicate/timer expectations generated.
    import csv

    rows = list(csv.DictReader((directory / "vectors/fault/input.csv").open(newline="")))
    times = [row.pop("timestamp_utc") for row in rows]
    frame = pd.DataFrame(
        [{k: float(v) if v else None for k, v in row.items()} for row in rows],
        index=pd.Index(times),
    )
    return card, frame


@pytest.mark.parametrize(
    "overrides",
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
    ],
)
def test_overrides_fail_closed(overrides):
    card, frame = example()
    with pytest.raises(SourceProfileError) as failure:
        evaluate(card, frame, overrides)
    assert failure.value.code == "invalid_parameter"


def test_caller_card_cannot_rewire_profile_units_stages_or_bounds():
    original, frame = example()
    changes = []
    wrong = copy.deepcopy(original)
    wrong["pipeline"]["profile"]["sourceRuleId"] = "FC2"
    changes.append(wrong)
    wrong = copy.deepcopy(original)
    wrong["pipeline"]["holdoff"] = 0
    changes.append(wrong)
    wrong = copy.deepcopy(original)
    wrong["roles"]["required"][0]["unit"] = "kPa"
    changes.append(wrong)
    wrong = copy.deepcopy(original)
    wrong["parameters"][0]["max"] = 10**400
    changes.append(wrong)
    for card in changes:
        with pytest.raises(SourceProfileError) as failure:
            evaluate(card, frame)
        assert failure.value.code == "invalid_card"


@pytest.mark.parametrize(
    "timestamps",
    [
        ["2026-01-01 00:00:00"] * 3,
        ["2026-01-01T00:00:00Z"] * 3,
        ["2026-01-01T00:00:00.000000001Z", "2026-01-01T00:05:00Z", "2026-01-01T00:10:00Z"],
        [True, False, True],
        ["2026-01-01T00:00:00.١Z", "2026-01-01T00:05:00Z", "2026-01-01T00:10:00Z"],
    ],
)
def test_clock_refusals_are_typed(timestamps):
    card, frame = example()
    frame.index = timestamps
    with pytest.raises(SourceProfileError) as failure:
        evaluate(card, frame)
    assert failure.value.code in {"invalid_timestamp", "timestamp_precision"}
    assert failure.value.path.startswith("/rows/")


def test_explicit_datetime_and_exact_binary_clock_agree_with_utc_tokens():
    card, frame = example()
    expected = evaluate(card, frame)
    dated = frame.copy()
    dated.index = pd.to_datetime(frame.index, utc=True)
    assert evaluate(card, dated) == expected
    numerical = frame.copy()
    numerical.index = [1767225600.0, 1767225900.0, 1767226200.0]
    assert evaluate(card, numerical) == expected
    frame.index = pd.RangeIndex(3)
    with pytest.raises(SourceProfileError):
        evaluate(card, frame)


def test_shape_obligations_precede_clocks_and_optional_columns_bind_null():
    card, frame = example(2)
    missing = frame.drop(columns="supply_fan_command")
    missing.index = [False] * len(missing)
    with pytest.raises(SourceProfileError) as failure:
        evaluate(card, missing)
    assert failure.value.code == "missing_column"
    frame["supply_fan_command"] = None
    assert evaluate(card, frame, {"confirmationSeconds": 0})["raw"] == [True, True, True]
    original = evaluate(card, frame)
    # Optional status can be absent: command supplies own proof when restored.
    frame["supply_fan_command"] = 1
    without_status = frame.drop(columns="supply_fan_operating_status")
    assert evaluate(card, without_status) == original


@pytest.mark.parametrize("value", ["5", True, float("inf"), 10**400])
def test_nonnumeric_role_cells_are_source_null_not_coerced(value):
    card, frame = example(2)
    frame["mixed_air_temperature"] = pd.Series(
        [value] * len(frame), index=frame.index, dtype=object
    )
    result = evaluate(card, frame, {"confirmationSeconds": 0})
    assert result["raw"] == [False, False, False]
    assert result["summary"] == {
        "status": "pass",
        "reason": None,
        "faultSeconds": 0,
        "coveredSeconds": 600,
        "activeSeconds": 600,
    }


def test_explicit_master_presence_and_child_precedence():
    card, _frame = example(8)
    profile = binding(card)
    untouched = resolve(profile, None)
    assert "mix_tol" not in untouched.explicit
    master = resolve(profile, {"mixTolerance": 3, "supplyTolerance": 2})
    assert master.wire["eps_mat"] == 3 and master.wire["eps_sat"] == 2
    child = resolve(profile, {"mixTolerance": 3, "supplyTolerance": 2, "supplyAirError": 1})
    assert child.wire["eps_mat"] == 3 and child.wire["eps_sat"] == 1


def test_arithmetic_overflow_is_an_error_not_a_verdict():
    card, frame = example(10)
    frame["mixed_air_temperature"] = 1e308
    frame["outdoor_air_intake_temperature"] = -1e308
    with pytest.raises(SourceProfileError) as failure:
        evaluate(card, frame)
    assert failure.value.code == "float_overflow" and failure.value.path == "/rows/0"


def test_underflow_is_an_error_not_clipping():
    card, frame = example(6)
    frame["terminal_unit_discharge_air_total_volume_flow_rate"] = 1e305
    with pytest.raises(SourceProfileError) as failure:
        evaluate(card, frame, {"designMinimumOutdoorAirFlow": 5e-324})
    assert failure.value.code == "float_underflow"


def test_production_imports_no_sql_or_dynamic_numeric_interpreter():
    from open_building_analytics import openfdd_profile

    directory = Path(openfdd_profile.__file__).parent
    for path in directory.rglob("*.py"):
        tree = ast.parse(path.read_text())
        imports = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
        imports += [
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        ]
        assert not any(
            name.split(".")[0] in {"psycopg", "subprocess", "ast", "sqlite3"} for name in imports
        )
        assert not any(
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in {"eval", "exec", "compile"}
            for node in ast.walk(tree)
        )
