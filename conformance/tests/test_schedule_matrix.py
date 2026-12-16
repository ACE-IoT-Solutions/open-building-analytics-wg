"""Matrix coverage must include every raw schedule request and reject extra evidence."""

import copy
import json
from pathlib import Path

import pytest

from conformance.build_matrix import build_matrix
from conformance.schedule_runtime import PROFILE, SLUGS

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("damage", [None, "missing", "unknown", "level"])
def test_schedule_matrix_uses_complete_source_inventory(damage):
    records = []
    for slug in SLUGS:
        ledger = json.loads(
            (ROOT / f"spec/profiles/{PROFILE}/_generated/{slug}-corpus.json").read_text()
        )
        records.extend(
            {
                "ruleId": "openfdd." + slug,
                "caseId": member["id"],
                "level": 2,
                "pass": True,
                "differences": [],
            }
            for member in ledger["members"]
        )
    assert len(records) == 525
    affected = records[0]["ruleId"]
    if damage == "missing":
        records.pop(0)
    elif damage == "unknown":
        extra = copy.deepcopy(records[0])
        extra["caseId"] = "unregistered-authority"
        records.append(extra)
    elif damage == "level":
        records[0]["level"] = 1
    matrix = build_matrix(
        [{"language": "python", "results": records, "_stale": False, "_path": "test.json"}]
    )
    for row in matrix["rules"]:
        if row["id"] not in {"openfdd." + slug for slug in SLUGS}:
            continue
        cell = row["languages"]["python"]
        assert cell["casesRequired"] > 0
        assert cell["status"] == ("failing" if damage and row["id"] == affected else "verified")
