"""Data-only checks for typed downloads and unavailable profile presentation."""

import builtins
import json
from pathlib import Path

from conformance.zone_comfort import RULES, PROFILE, membership, profile_cells
from scripts.zone_comfort.presentation import presentation, catalog_cases

ROOT = Path(__file__).resolve().parents[2]


def test_all_literal_vectors_and_original_diagrams_publish_without_csv():
    manifest, _ = membership(ROOT)
    for rule in RULES:
        card = ROOT / "rules/openfdd" / rule.split(".", 1)[1] / "card.yaml"
        public = {}
        value = presentation(ROOT, card, public)
        own = [case for case in manifest["cases"] if case["ruleId"] == rule]
        assert value["availability"] == "metadata_only"
        assert len(value["examples"]) == len(own)
        assert len(catalog_cases(ROOT, card)) == len(own)
        assert len(value["figures"]) == 3
        assert all(figure["alt"] for figure in value["figures"])
        assert not any(name.endswith(".csv") for name in public)
        for case in own:
            for kind in ("case", "request", "expected"):
                destination = f"{rule}/native/{case['caseId']}/{kind}.json"
                assert public[destination] == (ROOT / case[kind]["path"]).read_bytes()
        for figure in value["figures"]:
            destination = figure["url"].removeprefix("./vectors/")
            original = card.parent / "figures" / (figure["kind"] + ".svg")
            assert public[destination] == original.read_bytes()


def test_metadata_only_cells_cannot_gain_credit_or_import_sdk(monkeypatch):
    original_import = builtins.__import__

    def checked_import(name, *args, **kwargs):
        if name == "open_building_analytics" or name.startswith("open_building_analytics."):
            raise AssertionError("Unavailable presentation must not import the SDK")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", checked_import)
    for rule in RULES:
        card = json.loads(
            (ROOT / "rules/openfdd" / rule.split(".", 1)[1] / "card.yaml").read_bytes()
        )
        fake_report = {"evaluationProfile": PROFILE, "language": "python", "results": []}
        cell = profile_cells(ROOT, card, [fake_report])[PROFILE]["python"]
        assert cell["status"] == "not implemented"
        assert cell["casesPassed"] == 0 and cell["reports"] == []
