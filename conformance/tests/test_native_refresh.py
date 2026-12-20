"""Campaign aggregation cannot turn stale or conflicting native evidence current."""

import copy
import json

import pytest

from conformance.evidence_inputs import rule_digest
from conformance.tests import test_contract
from scripts import refresh_native_reports as refresh

corpus = test_contract.corpus


def reports(root):
    value = test_contract.report(root)
    value["cacheContext"] = "a" * 64
    paths = []
    for slug in ("first", "second"):
        rule = "oba." + slug
        row = copy.deepcopy(value)
        row["results"] = [r for r in row["results"] if r["ruleId"] == rule]
        row["ruleDigests"] = {
            rule: rule_digest(root, root / "rules/oba" / slug / "card.yaml", "python")
        }
        path = root / (slug + ".json")
        path.write_text(json.dumps(row))
        paths.append(path)
    return paths


def test_merge_preserves_actual_rows_and_captured_fingerprints(corpus, monkeypatch):
    monkeypatch.setattr(refresh, "ROOT", corpus)
    paths = reports(corpus)
    originals = [p.read_bytes() for p in paths]
    out = corpus / "combined.json"
    assert refresh.merge(paths, "python", out) == 2
    combined = json.loads(out.read_bytes())
    assert combined["results"] == [r for p in paths for r in json.loads(p.read_bytes())["results"]]
    assert [p.read_bytes() for p in paths] == originals
    (corpus / "rules/oba/first/vectors/fault/input.csv").write_text("changed input")
    assert refresh.merge(paths, "python", out) == 1
    assert set(json.loads(out.read_bytes())["ruleDigests"]) == {"oba.second"}
    assert [p.read_bytes() for p in paths] == originals


@pytest.mark.parametrize("mutation", ["context", "engine", "language", "profile", "duplicate"])
def test_merge_rejects_incompatible_or_duplicate_evidence(corpus, monkeypatch, mutation):
    monkeypatch.setattr(refresh, "ROOT", corpus)
    paths = reports(corpus)
    value = json.loads(paths[1].read_bytes())
    if mutation == "context":
        value["cacheContext"] = "b" * 64
    elif mutation == "engine":
        value["engine"] = "postgres"
    elif mutation == "language":
        value["language"] = "rust"
    elif mutation == "profile":
        value["evaluationProfile"] = "foreign"
    else:
        value = json.loads(paths[0].read_bytes())
    paths[1].write_text(json.dumps(value))
    out = corpus / "must-not-exist.json"
    with pytest.raises(ValueError, match="Cannot combine"):
        refresh.merge(paths, "python", out)
    assert not out.exists()
