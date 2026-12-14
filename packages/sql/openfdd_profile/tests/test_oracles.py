"""Frozen pre-native expectations only; no test writes or recomputes an oracle."""

import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from packages.sql.openfdd_profile import evaluate  # noqa: E402
from packages.sql.openfdd_profile.conformance import FIELDS  # noqa: E402
from packages.sql.openfdd_profile.transport import read_csv  # noqa: E402

CASES = sorted((ROOT / "rules/openfdd").glob("*/vectors/*/case.json"))
assert len(CASES) == 413, "Complete original369 plus separately frozen44 required"
assert len({(p.parents[2].name, json.loads(p.read_text())["id"]) for p in CASES}) == 413


@pytest.mark.parametrize(
    "path", CASES, ids=[p.parents[2].name + "/" + p.parent.name for p in CASES]
)
def test_literal_pre_native_source_fields(path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    clock, columns = read_csv(path.parent / "input.csv")
    params = dict(case["params"])
    if case.get("pollSeconds") is not None:
        params["pollSeconds"] = case["pollSeconds"]
    actual = evaluate("openfdd." + path.parents[2].name, clock, columns, params, root=ROOT)
    assert {field: actual[field] for field in FIELDS} == expected
    assert actual["executionDiagnostics"]["originalCTEsPreservedExceptPassthrough"]
