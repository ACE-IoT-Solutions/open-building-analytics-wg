"""Native report membership, freshness and profile-only credit."""

import builtins
from copy import deepcopy
import json
from pathlib import Path

import pytest

from conformance import terminal_setback as terminal

ROOT = Path(__file__).resolve().parents[2]


def report():
    return json.loads(
        (ROOT / "conformance/profile-results/terminal-setback-python.json").read_bytes()
    )


def cell(value):
    return terminal.profile_cells(ROOT, {"id": terminal.RULE}, value)[terminal.PROFILE][
        "languages"
    ]["python"]


def test_complete_current_native_report_receives_only_named_profile_credit():
    assert terminal.validate_report(report(), ROOT)
    assert cell([report()])["status"] == "verified"
    assert cell([report()])["casesPassed"] == 15
    assert cell([])["status"] == "unverified"
    assert terminal.profile_cells(ROOT, {"id": "openfdd.vav-1"}, [report()]) == {}


@pytest.mark.parametrize(
    "mutation",
    [
        "missing",
        "duplicate",
        "unknown",
        "foreign",
        "manifest",
        "level",
        "boolean-level",
        "passing-differences",
        "boolean-pass",
    ],
)
def test_report_membership_and_verdict_mutations_are_rejected(mutation):
    value = deepcopy(report())
    row = value["results"][0]
    if mutation == "missing":
        value["results"].pop()
    elif mutation == "duplicate":
        value["results"].append(deepcopy(row))
    elif mutation == "unknown":
        row["caseId"] = "unreviewed-case"
    elif mutation == "foreign":
        row["ruleId"] = "openfdd.vav-1"
    elif mutation == "manifest":
        value["membershipManifest"]["sha256"] = "0" * 64
    elif mutation == "level":
        row["level"] = 1
    elif mutation == "boolean-level":
        row["level"] = True
    elif mutation == "passing-differences":
        row["differences"] = ["unexpected"]
    else:
        row["pass"] = 1
    with pytest.raises(ValueError):
        terminal.validate_report(value, ROOT)
    assert cell([value])["status"] == "failing"


def test_stale_and_failed_reports_block_credit_even_alongside_a_good_report():
    stale = deepcopy(report())
    stale["corpusDigest"] = "0" * 64
    assert not terminal.validate_report(stale, ROOT)
    assert cell([report(), stale])["status"] == "stale"
    failed = deepcopy(report())
    failed["results"][0]["pass"] = False
    failed["results"][0]["differences"] = ["native mismatch"]
    assert cell([report(), failed])["status"] == "failing"
    for value in (stale, failed):
        assert cell([value])["casesPassed"] == 0


def test_metadata_inspection_does_not_import_or_call_the_native_sdk(monkeypatch):
    original = builtins.__import__

    def guarded(name, *args, **kwargs):
        if name.startswith("open_building_analytics"):
            raise AssertionError("Metadata inspection imported the SDK")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded)
    assert cell([report()])["status"] == "verified"
