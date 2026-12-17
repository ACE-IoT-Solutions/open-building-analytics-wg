"""Physical resource custody; execution remains gated by source review."""

import pytest

from open_building_analytics.minimum_oa import gate
from open_building_analytics.minimum_oa.errors import MinimumOaError


def test_missing_installed_bundle_cannot_borrow_ancestor_checkout(tmp_path, monkeypatch):
    repository = tmp_path / "checkout"
    (repository / "spec").mkdir(parents=True)
    (repository / "spec/VERSION").write_text("0.5.0\n")
    card = repository / "rules/openfdd/oa-1/card.yaml"
    card.parent.mkdir(parents=True)
    card.write_text('{"ancestorCheckoutMustNotBeRead":true}\n')
    installed = (
        repository / ".venv/lib/python3.13/site-packages/open_building_analytics/minimum_oa/gate.py"
    )
    installed.parent.mkdir(parents=True)
    installed.write_text("# isolated installed location with no own bundle\n")
    monkeypatch.setattr(gate, "__file__", str(installed))

    def cannot_read_borrowed_metadata(_):
        raise AssertionError("Installed package borrowed ancestor checkout metadata")

    monkeypatch.setattr(gate, "_strict", cannot_read_borrowed_metadata)
    with pytest.raises(ValueError, match="Missing shipped metadata closure"):
        gate._roots()
    with pytest.raises(MinimumOaError) as error:
        gate.ensure_available()
    assert error.value.code == "profile_unavailable"


def test_exact_development_layout_retains_explicit_checkout_source(tmp_path, monkeypatch):
    repository = tmp_path / "checkout"
    (repository / "spec").mkdir(parents=True)
    (repository / "spec/VERSION").write_text("0.5.0\n")
    module = repository / "packages/python/src/open_building_analytics/minimum_oa/gate.py"
    module.parent.mkdir(parents=True)
    module.write_text("# exact development location\n")
    monkeypatch.setattr(gate, "__file__", str(module))
    assert gate._roots() == (repository, repository / "rules/openfdd/oa-1/card.yaml")


def test_actual_qualified_default_selector_precedes_payload():
    from open_building_analytics.minimum_oa.public import evaluate_exact, preflight

    preflight()
    with pytest.raises(MinimumOaError) as error:
        evaluate_exact(b"\xff{not-json", rule_id="poison-unknown-selector")
    assert error.value.envelope() == {
        "profileId": "openfdd-minimum-oa-postgres-16b34032-v1",
        "ruleId": "openfdd.oa-1",
        "error": {
            "code": "rule_identity",
            "path": "",
            "message": "Expected exact OA-1 rule selector.",
            "sourceSqlState": None,
        },
    }


@pytest.mark.parametrize("poison", [b"\xff{not-json", b"{not-json"])
def test_actual_qualified_default_strict_decoder(poison):
    from open_building_analytics.minimum_oa.public import evaluate_exact

    with pytest.raises(MinimumOaError) as error:
        evaluate_exact(poison)
    assert error.value.envelope() == {
        "profileId": "openfdd-minimum-oa-postgres-16b34032-v1",
        "ruleId": "openfdd.oa-1",
        "error": {
            "code": "strict_json",
            "path": "",
            "message": "Request must be strict UTF-8 JSON.",
            "sourceSqlState": None,
        },
    }
