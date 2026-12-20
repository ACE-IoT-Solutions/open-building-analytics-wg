"""Historical witness/metadata-preaccess mechanics only, never an OA evaluator."""

import json
from pathlib import Path

import jsonschema
import pytest

from conformance.tests.test_minimum_oa_profile import build_qualified_context
from scripts.minimum_oa import authority_v2 as v2
from scripts.minimum_oa.validate import validate

ROOT = Path(__file__).resolve().parents[2]
RESOURCE_REFUSALS: tuple[type[Exception], ...] = (ValueError, OSError)


@pytest.fixture
def qualified_context(tmp_path):
    return build_qualified_context(tmp_path)


def witnesses(root):
    contract = v2.checked_contract(root)
    return contract["historicalAuthoringRefs"] + contract.get("historicalTestRefs", [])


def test_exact_1251_migration_preserves_every_member_byte_and_101_contract():
    old = json.loads(v2.frozen(ROOT, "v1/authority-index.json", v2.V1_INDEX))
    before = {r["path"]: r["sha256"] for r in old["files"]}
    contract, index = v2.snapshots(ROOT)
    after = {r["path"]: r["sha256"] for r in json.loads(index)["files"]}
    assert len(before) == len(after) == 1251
    restored = json.loads(contract)
    refs = restored.pop("historicalAuthoringRefs")
    assert len(refs) == 21
    for ref in refs:
        assert before.pop(ref["originalPath"]) == after.pop(ref["path"]) == ref["sha256"]
        assert not ref["path"].endswith("card.yaml")
    assert before == after and len(before) == 1230
    restored.pop("authorityContractVersion")
    restored["authorityIndexSha256"] = v2.V1_INDEX
    assert restored == json.loads(v2.frozen(ROOT, "v1/contract.json", v2.V1_CONTRACT))
    assert len(v2.resources(ROOT)) == 1251


def test_current_oa_preservation_ignores_only_declared_unrelated_live_bytes(qualified_context):
    root = qualified_context
    path = root / "rules/openfdd/cmd-1/card.yaml"
    path.write_bytes(path.read_bytes() + b"\n")
    assert len(v2.resources(root)) == 1251
    assert validate(root)["cases"] == 101


@pytest.mark.parametrize("mutation", ["missing", "changed", "internal-alias"])
def test_assembly_and_actual_python_gate_refuse_historical_witness_mutations(
    qualified_context, mutation, monkeypatch
):
    from open_building_analytics.minimum_oa import gate
    from open_building_analytics.minimum_oa.errors import MinimumOaError

    root = qualified_context
    monkeypatch.setattr(gate, "_roots", lambda: (root, root / "rules/openfdd/oa-1/card.yaml"))
    gate.ensure_available()
    path = root / witnesses(root)[0]["path"]
    body = path.read_bytes()
    if mutation == "changed":
        path.write_bytes(body + b"\n")
    else:
        path.unlink()
        if mutation == "internal-alias":
            alias = root / "same-hash-internal-witness"
            alias.write_bytes(body)
            path.symlink_to(alias)
            assert v2.sha(path.read_bytes()) == v2.sha(body)
    with pytest.raises(RESOURCE_REFUSALS):
        v2.resources(root)
    with pytest.raises(MinimumOaError):
        gate.ensure_available()


def test_remaining_scientific_resource_drift_still_fails_closed(qualified_context):
    root = qualified_context
    path = root / "spec/minimum-oa/v1/request.schema.json"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Immutable OA authority changed"):
        v2.resources(root)


def test_unknown_contract_and_split_epochs_do_not_fall_back(qualified_context):
    root = qualified_context
    path = root / v2.NATIVE[0] / "contract.json"
    body = path.read_bytes()
    path.write_bytes(body + b"\n")
    with pytest.raises(ValueError, match="Unknown OA authority contract"):
        v2.checked_contract(root)
    path.write_bytes(body)
    (root / v2.NATIVE[1] / "contract.json").write_bytes(b"{}\n")
    with pytest.raises(ValueError, match="Split OA native authority"):
        v2.checked_contract(root)


def test_preservation_membership_cannot_drop_or_change_declared_original(qualified_context):
    root = qualified_context
    refs = witnesses(root)
    records = [{"path": r["originalPath"], "sha256": r["sha256"]} for r in refs]
    with pytest.raises(ValueError, match="exact preservation membership"):
        v2.preservation_refs(root, {"files": records[:-1]})
    records[0]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="preservation binding differs"):
        v2.preservation_refs(root, {"files": records})


def test_current_live_authoring_schema_is_still_validated(qualified_context):
    root = qualified_context
    path = root / "spec/rule-card.schema.json"
    path.write_text(
        json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "not": {}})
    )
    assert len(v2.resources(root)) == 1251
    with pytest.raises(jsonschema.ValidationError):
        validate(root)


def test_exact_v1_context_keeps_original_preservation_locations(qualified_context):
    root = qualified_context
    refs = witnesses(root)
    for ref in refs:
        (root / ref["originalPath"]).write_bytes((root / ref["path"]).read_bytes())
    for source in v2.NATIVE:
        for name, digest in [
            ("contract.json", v2.V1_CONTRACT),
            ("authority-index.json", v2.V1_INDEX),
        ]:
            (root / source / name).write_bytes(v2.frozen(ROOT, "v1/" + name, digest))
    assert len(v2.resources(root)) == 1251
    assert validate(root)["cases"] == 101


def test_existing_incomplete_owned_bundle_does_not_borrow_checkout(qualified_context, monkeypatch):
    from open_building_analytics.minimum_oa import gate
    from open_building_analytics.minimum_oa.errors import MinimumOaError

    root = qualified_context
    module = root / "packages/python/src/open_building_analytics/minimum_oa"
    monkeypatch.setattr(gate, "__file__", str(module / "gate.py"))
    bundle = module / "bundle"
    bundle.mkdir()
    actual, _ = gate._roots()
    assert actual == bundle
    with pytest.raises(MinimumOaError):
        gate.ensure_available()
    bundle.rmdir()
    bundle.symlink_to(root)
    with pytest.raises(ValueError, match="Own OA bundle"):
        gate._roots()


def test_historical_corpus_writer_refuses_v2_before_mutation(monkeypatch):
    from scripts.minimum_oa import corpus

    monkeypatch.setattr(
        corpus, "write", lambda *_: pytest.fail("historical writer reached mutation")
    )
    with pytest.raises(ValueError, match="cannot overwrite"):
        corpus.main()


def test_historical_build_hook_inverse_is_exact_and_unknown_changes_remain_visible():
    from conformance.tests.oa_authority_v2_support import LEDGER, before_oa_build_hook

    from conformance.tests.chw_authority_v4_support import before_chw_v4_build_hook
    from conformance.tests.chw_authority_v4_support import ANCHOR_LEDGER

    for name, record in json.loads(LEDGER.read_bytes()).items():
        body = (
            ROOT / "docs/evidence/chw-v6-normal-tooling-20261217/_generated/v4-source" / name
        ).read_bytes()
        import hashlib

        anchors = json.loads(ANCHOR_LEDGER.read_bytes())
        assert hashlib.sha256(body).hexdigest() == anchors[name]["afterSha256"]
        body = before_chw_v4_build_hook(name, body)
        assert before_oa_build_hook(name, body) == (ROOT / record["preimagePath"]).read_bytes()
        assert before_oa_build_hook(name, body + b"\n") == body + b"\n"
    assert before_oa_build_hook("unrelated", b"unknown") == b"unknown"
