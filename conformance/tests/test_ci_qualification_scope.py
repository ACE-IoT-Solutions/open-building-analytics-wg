"""New claims require evidence; unchanged gaps never become freshly verified."""

import pytest
from typing import Any

from scripts.ci.qualify import verify_selected


def matrix(status="stale") -> dict[str, Any]:
    return {"rules": [{"id": "example.first", "languages": {"python": {"status": status}}}]}


def plan(ids):
    return {"rules": {"python": ids}, "profiles": {}}


def test_ui_only_change_can_retain_an_existing_gap_without_claiming_verification():
    value = matrix()
    verify_selected(value, plan([]))
    assert value["rules"][0]["languages"]["python"]["status"] == "stale"


@pytest.mark.parametrize("status", ["stale", "failing", "unverified", "not implemented"])
def test_changed_rule_cannot_pass_without_its_current_qualification(status):
    with pytest.raises(ValueError, match="lack passing evidence"):
        verify_selected(matrix(status), plan(["example.first"]))


def test_changed_rule_with_current_evidence_passes():
    verify_selected(matrix("verified"), plan(["example.first"]))


def test_unknown_selected_rule_and_profile_are_not_silently_skipped():
    with pytest.raises(ValueError, match="Unknown changed rule"):
        verify_selected(matrix(), plan(["example.missing"]))
    with pytest.raises(ValueError, match="Unknown or unqualified changed profile"):
        verify_selected(matrix(), {"rules": {}, "profiles": {"python": ["missing-profile"]}})
