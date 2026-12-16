"""Available but inconsistent profile declarations must fail aggregate admission."""

from copy import deepcopy
import json

import pytest

from conformance import build_matrix as aggregate
from conformance import profile_matrix
from conformance import profiles as p
from conformance.tests.test_evaluation_profiles import build_context, card


@pytest.fixture(scope="module")
def context(tmp_path_factory):
    return build_context(tmp_path_factory.mktemp("profile-matrix-exit"))


@pytest.mark.parametrize("status", ["implemented", "verified"])
@pytest.mark.parametrize(
    "field,value",
    [
        ("path", "packages/missing.py"),
        ("authorityId", "superseded-authority"),
        ("membershipManifest", {"path": "other.json", "sha256": "0" * 64}),
        ("unexpected", True),
    ],
)
def test_declared_inconsistent_profile_is_failing(context, status, field, value):
    configured = card(context, admitted=True)
    record = configured["implementations"]["python"]["profiles"][p.SZVAV]
    record.update(status=status)
    record[field] = value
    cell = profile_matrix.profile_cells(context, configured, [])[p.SZVAV]["languages"]["python"]
    assert cell["status"] == "failing"
    assert cell["casesPassed"] == 0


@pytest.mark.parametrize("status", [None, "not_implemented", "not_expressible"])
def test_absent_or_unavailable_profile_stays_unimplemented(context, status):
    configured = card(context, admitted=status is not None)
    if status is not None:
        configured["implementations"]["python"]["profiles"][p.SZVAV]["status"] = status
    cell = profile_matrix.profile_cells(context, configured, [])[p.SZVAV]["languages"]["python"]
    assert cell["status"] == "not implemented"
    assert cell["casesPassed"] == 0


def test_declared_profile_without_own_subset_is_failing(context, monkeypatch):
    configured = card(context, admitted=True)
    manifest, reference = p.membership(context, p.SZVAV)
    manifest = deepcopy(manifest)
    manifest["cases"] = [r for r in manifest["cases"] if r["ruleId"] != configured["id"]]
    monkeypatch.setattr(profile_matrix, "membership", lambda *_: (manifest, reference))
    cell = profile_matrix.profile_cells(context, configured, [])[p.SZVAV]["languages"]["python"]
    assert cell["status"] == "failing"
    assert cell["casesRequired"] == cell["casesPassed"] == 0
    assert "no own profile membership subset" in cell["reason"]


@pytest.mark.parametrize("available", [False, True])
def test_aggregate_main_fails_inconsistent_available_profile_only(
    context,
    tmp_path,
    monkeypatch,
    capsys,
    available,
):
    configured = card(context, admitted=available)
    if available:
        configured["implementations"]["python"]["profiles"][p.SZVAV]["path"] = "wrong.py"
    scopes = profile_matrix.profile_cells(context, configured, [])
    # Isolate CLI aggregation from report loading and filesystem digest work;
    # use the real profile-cell decision above rather than a fabricated status.
    matrix = {"rules": [{"id": configured["id"], "languages": {}, "profiles": scopes}]}
    monkeypatch.setattr(aggregate, "load_reports", lambda *_: [])
    monkeypatch.setattr(p, "load_profile_reports", lambda *_: [])
    monkeypatch.setattr(aggregate, "build_matrix", lambda *_args, **_kwargs: matrix)
    monkeypatch.setattr(aggregate, "markdown", lambda *_: "test matrix\n")
    output = tmp_path / "matrix.json"
    monkeypatch.setattr(
        "sys.argv",
        [
            "build_matrix.py",
            "--out",
            str(output),
            "--markdown",
            str(tmp_path / "matrix.md"),
        ],
    )
    assert aggregate.main() == int(available)
    saved = json.loads(output.read_text())
    assert saved["rules"][0]["profiles"] == scopes
    if available:
        assert f"{configured['id']}/{p.SZVAV}/python:" in capsys.readouterr().out
