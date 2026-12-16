"""The catalog counts structured vectors and CSV vectors without double credit."""

import pytest

from scripts.build_rule_index import build, vector_count


@pytest.mark.parametrize("names", [["case.json"], ["request.json"], ["case.json", "request.json"]])
def test_one_vector_folder_gets_one_credit(tmp_path, names):
    folder = tmp_path / "fault"
    folder.mkdir()
    for name in [*names, "expected.json", "authority.json"]:
        (folder / name).write_text("{}")
    assert vector_count(tmp_path) == 1


def test_all_525_admitted_structured_schedule_vectors_are_visible():
    rows = {row["id"]: row["vectorCount"] for row in build()["rules"]}
    assert {
        key: rows[key]
        for key in [
            "openfdd.sched-1",
            "openfdd.sched-247",
            "openfdd.sched-motor-offhrs",
            "openfdd.short-cycle",
        ]
    } == {
        "openfdd.sched-1": 109,
        "openfdd.sched-247": 118,
        "openfdd.sched-motor-offhrs": 147,
        "openfdd.short-cycle": 151,
    }
