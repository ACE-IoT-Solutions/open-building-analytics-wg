"""Metadata-only publication cases; no renderer, SDK or database calls."""

import json
from pathlib import Path

from scripts.utility_si_presentation import case_record, presentation, FILES

ROOT = Path(__file__).resolve().parents[2]


def test_real_request_and_typed_aggregate_downloads_without_csv():
    for slug in ("util-interval", "util-monthly"):
        card = ROOT / ("rules/openfdd/" + slug + "/card.yaml")
        published = {}
        value = presentation(card, published)
        assert value["historyRolesOptional"] is True
        assert len(value["examples"]) == 7
        assert all(item["title"] and "request" in item["links"] for item in value["examples"])
        assert len([name for name in published if name.endswith(".json")]) == 7 * len(FILES)
        assert not any(name.endswith(".csv") for name in published)
        assert all("raw" not in json.loads(item["expectedJson"]) for item in value["examples"])
        for case in card.parent.glob("vectors/*/case.json"):
            record = case_record(case, "openfdd." + slug)
            assert record["inputFormat"] == "utility-si-multi-relation-json-v1"
            assert record["links"]["input"].endswith("/request.json")
            assert record["links"]["expected-sql"].endswith("/expected-sql.json")


def test_original_figures_publish_verbatim_with_accessible_descriptions():
    for slug in ("util-interval", "util-monthly"):
        card = ROOT / "rules/openfdd" / slug / "card.yaml"
        published = {}
        value = presentation(card, published)
        assert {figure["kind"] for figure in value["figures"]} == {
            "equipment",
            "logic",
            "aggregation",
        }
        for figure in value["figures"]:
            assert figure["title"] and figure["alt"]
            asset = figure["url"].removeprefix("./vectors/")
            original = card.parent / "figures" / (figure["kind"] + ".svg")
            assert published[asset] == original.read_bytes()


def test_typed_sql_expectations_are_manifest_bound():
    manifest = json.loads(
        (ROOT / "spec/evaluation-profiles/_generated/utility-si-v1.json").read_bytes()
    )
    assert manifest["schemaVersion"] == "oba-utility-si-profile-membership-v1"
    assert len(manifest["cases"]) == 14
    for case in manifest["cases"]:
        assert case["expectedSQL"]["path"].endswith("/expected-sql.json")
