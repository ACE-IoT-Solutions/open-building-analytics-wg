"""Publication copies independent hand data; it never evaluates a rule."""

import copy
import hashlib
from pathlib import Path

import pytest

from conformance.condenser_water_protocol import KINDS, PROFILE, RULES, membership
from scripts.cw_primary import presentation as publisher

ROOT = Path(__file__).resolve().parents[2]


def test_all21_hand_triples_publish_as63_original_byte_copies():
    manifest, _ = membership(ROOT)
    public = {}
    for rule in RULES:
        path = ROOT / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
        view = publisher.presentation(ROOT, path, public)
        assert view["profileId"] == PROFILE
        assert len(view["examples"]) == 7
        assert {row["kind"] for row in view["examples"]} == KINDS
        for example in view["examples"]:
            original = next(row for row in manifest["cases"] if row["caseId"] == example["id"])
            assert len(example["files"]) == 3
            for file in example["files"]:
                reference = original[file["name"].removesuffix(".json")]
                raw = public[file["url"].removeprefix("./vectors/")]
                assert raw == (ROOT / reference["path"]).read_bytes()
                assert hashlib.sha256(raw).hexdigest() == file["sha256"] == reference["sha256"]
    assert len(public) == 63


def test_missing_kind_or_conflicting_destination_refuses(monkeypatch):
    manifest, ref = membership(ROOT)
    broken = copy.deepcopy(manifest)
    broken["cases"].pop(0)
    path = ROOT / "rules/openfdd/cw-apr-1/card.yaml"
    monkeypatch.setattr(publisher, "membership", lambda _: (broken, ref))
    with pytest.raises(ValueError, match="seven original kinds"):
        publisher.presentation(ROOT, path, {})
    monkeypatch.setattr(publisher, "membership", lambda _: (manifest, ref))
    public = {}
    view = publisher.presentation(ROOT, path, public)
    public[view["examples"][0]["files"][0]["url"].removeprefix("./vectors/")] = b"changed"
    with pytest.raises(ValueError, match="Conflicting"):
        publisher.presentation(ROOT, path, public)
