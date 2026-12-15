"""Validate frozen hand data/serialization only; no observations or rules evaluated."""

import hashlib
import json
import math
from pathlib import Path
import runpy

import pytest

from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "docs/evidence/vpacc-rich-hand-contracts"
RECORDS = sorted((BASE / "hand").glob("*/*.json"))
SERIALIZER = runpy.run_path(str(BASE / "tools/materialize.py"))


def read(path):
    return json.loads(path.read_text())


def test_hand_authority_frozen_before_literal_materialization():
    freeze = read(BASE / "hand-freeze.json")
    assert freeze["cases"] == len(RECORDS) == 73
    assert freeze["materializationRun"] is False
    assert freeze["nativeCandidateExists"] is False
    for item in freeze["files"]:
        assert hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"]


@pytest.mark.parametrize("record_path", RECORDS, ids=lambda p: p.parent.name + "/" + p.stem)
def test_complete_rich_literal_schema_projection_and_consistency(record_path):
    record = read(record_path)
    for source, pin in [
        ("sourceCase", "sourceCaseSha256"),
        ("sourceInput", "sourceInputSha256"),
        ("legacyExpected", "legacyExpectedSha256"),
    ]:
        assert hashlib.sha256((ROOT / record[source]).read_bytes()).hexdigest() == record[pin]
    old = read(ROOT / record["legacyExpected"])
    artifact = read(BASE / "_generated/expected" / (record["case"] + ".json"))
    assert artifact == SERIALIZER["project"](ROOT, record, read(BASE / "hand/clock-literals.json"))
    assert validator("vpacc-native-result.schema.json", ROOT).is_valid(artifact)
    if "error" in old:
        assert artifact == {**old, "error": {**old["error"], "path": "/frame/timestamps/2"}}
        assert "summary" not in artifact and "diagnostics" not in artifact
        return
    diag = artifact["diagnostics"]
    projection = {key: artifact[key] for key in ["policyId", "raw", "confirmed", "summary"]}
    projection["diagnostics"] = {key: diag[key] for key in ["upperCusum", "lowerCusum"]}
    assert projection == old
    assert artifact["raw"] == artifact["confirmed"]
    assert all(len(diag[key]) == record["rows"] for key in record["series"])
    # Consistency checks on authored expected literals; never produce/modify an expectation.
    assert diag["validSampleCount"] == sum(type(v) is bool for v in artifact["raw"])
    assert diag["upperCrossingCount"] == sum(diag["upperCrossing"])
    assert diag["lowerCrossingCount"] == sum(diag["lowerCrossing"])
    assert diag["upperPeak"] == max([0, *diag["upperCusum"]])
    assert diag["lowerPeak"] == min([0, *diag["lowerCusum"]])
    for index, raw in enumerate(artifact["raw"]):
        if type(raw) is bool:
            assert diag["rowReason"][index] is None
        if diag["resetReasons"][index]:
            assert not diag["upperCrossing"][index] and not diag["lowerCrossing"][index]
        for name in ["upperCusum", "lowerCusum"]:
            if diag[name][index] == 0:
                assert math.copysign(1, diag[name][index]) == 1
