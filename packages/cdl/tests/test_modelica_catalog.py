"""Metadata selection controls, not numerical expectations or exported Modelica parity."""

from copy import deepcopy
from pathlib import Path
import pytest
from packages.cdl.generator.run import registry
from packages.cdl.modelica import collect_defaults
from packages.cdl.transport import InputError

ROOT = Path(__file__).resolve().parents[3]


def test_declared_unavailable_profiles_are_not_configuration_exports():
    cards = registry(ROOT)
    profiles = collect_defaults.configurations(ROOT)
    expected = {
        key
        for key, card in cards.items()
        if card["implementations"]["cdl"]["status"] != "not_implemented"
    }
    assert len(cards) == 31 and len(expected) == 16
    assert {profile["ruleId"] for profile in profiles} == expected
    assert all(
        profile["source"] == "structure-only-default-export-no-golden-assertion"
        for profile in profiles
    )


def test_claimed_unsupported_source_mapping_must_fail(monkeypatch):
    card = deepcopy(registry(ROOT)["openfdd.fc1"])
    card["implementations"]["cdl"].update(status="implemented", expressible=True)
    monkeypatch.setattr(collect_defaults, "registry", lambda _: {card["id"]: card})
    with pytest.raises(InputError) as error:
        collect_defaults.configurations(ROOT)
    assert error.value.record["code"] == "not_implemented"


def test_inconsistent_claim_is_not_silently_filtered(monkeypatch):
    card = deepcopy(registry(ROOT)["openfdd.fc1"])
    card["implementations"]["cdl"]["status"] = "implemented"
    monkeypatch.setattr(collect_defaults, "registry", lambda _: {card["id"]: card})
    with pytest.raises(SystemExit, match="marked inexpressible"):
        collect_defaults.configurations(ROOT)
