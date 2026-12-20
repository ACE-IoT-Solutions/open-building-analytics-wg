"""Registered authority metadata only; no scientific evaluation or SDK substitute."""

import hashlib
import json

import pytest

from open_building_analytics.chilled_water import gate
from open_building_analytics.chilled_water.errors import ChilledWaterError
from scripts.chilled_water.admission import unavailable_bytes
from scripts.chilled_water.historical_fixture import restore
from scripts.chilled_water.prepare_resources import (
    CARD,
    EVIDENCE,
    MANIFEST,
    MUTABLE,
    PYTHON,
    REGISTRY,
    ROOT,
    RUST,
    prepare,
)
from scripts.chilled_water.schema_migration import LANGUAGES, PATHS, PROFILE
from scripts.minimum_oa.validate import validator


def test_registered_authority_is_complete_and_has_no_mutable_member():
    resources, contract_body, index_body, _, ledger = prepare()
    assert ledger["expectedCaseIdsUnchanged"]
    live = json.loads((ROOT / MANIFEST).read_bytes())["availability"]
    assert ledger["allLiveCapabilitiesNIM"] == (live == "metadata_only")
    contract = json.loads(contract_body)
    index = json.loads(index_body)
    assert len(resources) == len(index["files"]) == 933
    assert not set(resources).intersection(MUTABLE)
    assert hashlib.sha256(index_body).hexdigest() == contract["authorityIndexSha256"]
    for directory in [PYTHON, RUST]:
        snapshots = ROOT / directory / "source/_generated"
        assert (snapshots / "contract.json").read_bytes() == contract_body
        assert (snapshots / "authority-index.json").read_bytes() == index_body
    for item in index["files"]:
        assert hashlib.sha256(resources[item["path"]]).hexdigest() == item["sha256"]
    assert "spec/rule-card.schema.json" not in resources
    assert (
        "docs/evidence/joint-r17-apar-schema-chw-recut-20261217/_generated/"
        "witnesses/rule-card-proposed.json"
    ) in resources
    assert "spec/roles/oba-roles.json" in resources
    assert "spec/chw-low-delta/v1/role-bindings.json" in resources
    assert (
        sum(name.endswith("/request.json") and "/native-vectors/" in name for name in resources)
        == 66
    )
    assert (
        sum(name.endswith("/expected.json") and "/native-vectors/" in name for name in resources)
        == 66
    )
    for name in ["__init__.py", "binding.py", "input.py", "native.py", "errors.py"]:
        assert (PYTHON / name).as_posix() in resources


def test_full_card_postimages_change_only_reviewed_metadata():
    _, contract_body, _, qualified, _ = prepare()
    contract = json.loads(contract_body)
    before = {name: json.loads(body) for name, body in unavailable_bytes(ROOT).items()}
    after = {name: json.loads(body) for name, body in qualified.items()}
    reference = {"path": MANIFEST, "sha256": hashlib.sha256(qualified[MANIFEST]).hexdigest()}
    manifest = before[MANIFEST]
    manifest["availability"] = "qualified"
    assert after[MANIFEST] == manifest
    # Qualification owns the CHW entry and preserves every current foreign profile.
    registry = json.loads((ROOT / REGISTRY).read_bytes())
    registry["profiles"][PROFILE] = reference
    assert after[REGISTRY] == registry
    card = before[CARD]
    for language in LANGUAGES:
        record = card["implementations"][language]
        assert record["status"] == "not_implemented" and record["path"] is None
        cap = record["profiles"][PROFILE]
        cap["membershipManifest"] = reference
        if language in PATHS:
            cap.update(status="implemented", path=PATHS[language])
    assert after[CARD] == card
    validator("rule-card.schema.json", ROOT).validate(card)
    assert hashlib.sha256(qualified[CARD]).hexdigest() == contract["qualifiedCardSha256"]
    assert after[CARD]["pipeline"]["chilledWaterLowDelta"]["roleBindings"].endswith(
        "role-bindings.json"
    )
    # The own-card recipe starts from the preserved unavailable preimage.
    original_card = json.loads(unavailable_bytes(ROOT)[CARD])
    assert (
        original_card["implementations"]["python"]["profiles"][PROFILE]["status"]
        == "not_implemented"
    )


def test_historical_prototype_does_not_qualify_registered_gate(tmp_path):
    output = tmp_path / "historical"
    restore(output, ROOT)
    with pytest.raises(ChilledWaterError) as caught:
        gate._ensure_at_root(output)
    assert caught.value.code == "profile_unavailable"
    old = json.loads((ROOT / EVIDENCE / "prototype-v3/python/contract.json").read_bytes())
    assert hashlib.sha256((output / CARD).read_bytes()).hexdigest() == old["qualifiedCardSha256"]
