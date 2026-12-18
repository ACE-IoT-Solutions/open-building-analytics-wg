"""Saved report acceptance only; no SDK, formula or backend calls."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from conformance.profiles import validate_report
from conformance.utility_si_matrix import profile_cells

ROOT = Path(__file__).resolve().parents[2]


def report():
    return json.loads((ROOT / "conformance/profile-results/utility-si-sql.json").read_bytes())


def test_actual_installed_sql_report_is_fresh():
    assert validate_report(report(), ROOT)


def test_report_cannot_claim_native_python_or_another_engine():
    value = report()
    value["language"] = "python"
    with pytest.raises(ValueError, match="Unsupported profile report language"):
        validate_report(value, ROOT)
    value = report()
    value["engine"] = "PostgreSQL14"
    with pytest.raises(ValueError, match="named PostgreSQL17.12"):
        validate_report(value, ROOT)


def test_partial_and_duplicate_saved_reports_cannot_qualify():
    value = report()
    value["results"].pop()
    with pytest.raises(ValueError, match="membership"):
        validate_report(value, ROOT)


def test_direct_matrix_cannot_accept_duplicate_or_wrong_engine_evidence():
    card = json.loads((ROOT / "rules/openfdd/util-interval/card.yaml").read_bytes())
    original = report()
    profile = original["evaluationProfile"]
    assert (
        profile_cells(ROOT, card, [original])[profile]["languages"]["sql"]["status"] == "verified"
    )
    duplicate = deepcopy(original)
    duplicate["results"].append(deepcopy(original["results"][0]))
    wrong_engine = deepcopy(original)
    wrong_engine["engine"] = "PostgreSQL14"
    for value in [duplicate, wrong_engine]:
        cell = profile_cells(ROOT, card, [value])[profile]["languages"]["sql"]
        assert cell["status"] == "failing" and cell["casesPassed"] == 0
    value = report()
    value["results"][-1] = deepcopy(value["results"][0])
    with pytest.raises(ValueError, match="membership"):
        validate_report(value, ROOT)
