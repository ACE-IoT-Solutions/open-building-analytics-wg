"""Zone saved evidence must reach the shared matrix without changing default capabilities."""

import json

import pytest

from conformance import build_matrix as aggregate
from conformance import profile_matrix, profiles
from conformance.tests.test_zone_comfort_report_admission import (
    ROOT,
    candidate_report,
    no_sdk_import,  # noqa: F401 - enforce the consumer SDK import veto
)
from conformance.zone_comfort import PROFILE, membership


@pytest.mark.parametrize("with_report", [False, True])
def test_zone_saved_cells_reach_matrix_cli(tmp_path, monkeypatch, capsys, with_report):
    card = json.loads((ROOT / "rules/openfdd/zone-co2-hi/card.yaml").read_bytes())
    reports = [candidate_report()] if with_report else []
    scopes = profile_matrix.profile_cells(ROOT, card, reports)
    manifest, _ = membership(ROOT)
    scope = scopes[PROFILE]
    assert {
        key: scope[key]
        for key in ("authorityId", "outputContractId", "conformanceLevel", "seriesSemantics")
    } == {
        key: manifest[key]
        for key in ("authorityId", "outputContractId", "conformanceLevel", "seriesSemantics")
    }
    assert set(scope["languages"]) == {"python"}
    cell = scope["languages"]["python"]
    assert cell["status"] == ("verified" if with_report else "unverified")
    assert cell["casesRequired"] == 9
    assert cell["casesPassed"] == (9 if with_report else 0)
    assert card["implementations"]["python"]["status"] == "not_implemented"
    assert card["implementations"]["python"]["profiles"][PROFILE]["status"] == "implemented"

    # Real Zone admission above; isolate unrelated runtimes and global digests.
    matrix = {"rules": [{"id": card["id"], "languages": {}, "profiles": scopes}]}
    monkeypatch.setattr(aggregate, "load_reports", lambda *_: [])
    monkeypatch.setattr(profiles, "load_profile_reports", lambda *_: [])
    monkeypatch.setattr(aggregate, "build_matrix", lambda *_args, **_kwargs: matrix)
    monkeypatch.setattr(aggregate, "markdown", lambda *_: "test matrix\n")
    output = tmp_path / "matrix.json"
    monkeypatch.setattr(
        "sys.argv",
        ["build_matrix.py", "--out", str(output), "--markdown", str(tmp_path / "matrix.md")],
    )
    assert aggregate.main() == int(not with_report)
    assert json.loads(output.read_bytes())["rules"][0]["profiles"] == scopes
    if not with_report:
        assert f"{card['id']}/{PROFILE}/python:" in capsys.readouterr().out
