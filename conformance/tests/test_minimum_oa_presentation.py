"""Static teaching publication copies independent assets; never runs a detector."""

import hashlib
import json
from pathlib import Path

from scripts.minimum_oa_presentation import assets

ROOT = Path(__file__).resolve().parents[2]


def test_all_original_101_case_assets_remain_exact():
    published = assets(ROOT)
    index = json.loads(published["minimum-oa/index.json"])
    manifest = json.loads(
        (ROOT / "spec/evaluation-profiles/_generated/oa1-aggregate-v1.json").read_bytes()
    )
    assert index["conformanceLevel"] == 1 and len(index["examples"]) == 101
    assert len(published) == 304
    assert {row["id"] for row in index["examples"]} == {row["caseId"] for row in manifest["cases"]}
    for original, row in zip(manifest["cases"], index["examples"], strict=True):
        assert row["id"] == original["caseId"] and row["kind"] == original["kind"]
        for kind in ("case", "request", "expected"):
            reference = row[kind]
            body = published[reference["url"].removeprefix("./")]
            assert body == (ROOT / original[kind]["path"]).read_bytes()
            assert hashlib.sha256(body).hexdigest() == original[kind]["sha256"]


def test_profile_evidence_and_global_availability_are_not_rewritten():
    before = (ROOT / "rules/openfdd/oa-1/card.yaml").read_bytes()
    published = assets(ROOT)
    assert (ROOT / "rules/openfdd/oa-1/card.yaml").read_bytes() == before
    assert not any(name.endswith(("report.json", "card.yaml")) for name in published)
    card = json.loads(before)
    assert all(
        record["status"] == "not_implemented" and record["path"] is None
        for record in card["implementations"].values()
    )
