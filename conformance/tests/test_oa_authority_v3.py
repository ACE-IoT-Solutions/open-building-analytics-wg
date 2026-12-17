"""One portable OA test witness, preserving every independent byte; metadata only."""

import json
from pathlib import Path

import pytest

from conformance.tests.test_minimum_oa_profile import build_qualified_context
from scripts.minimum_oa import authority_v3 as v3
from scripts.minimum_oa.validate import validate

ROOT = Path(__file__).resolve().parents[2]
REFUSALS: tuple[type[Exception], ...] = (ValueError, OSError)


@pytest.fixture
def context(tmp_path):
    return build_qualified_context(tmp_path)


def test_exact_one_of1251_move_and_contract_inverse():
    old = json.loads((ROOT / v3.EVIDENCE / "v2/authority-index.json").read_bytes())
    before = {r["path"]: r["sha256"] for r in old["files"]}
    body, index = v3.snapshots(ROOT)
    after = {r["path"]: r["sha256"] for r in json.loads(index)["files"]}
    assert len(before) == len(after) == 1251
    assert before.pop(v3.TEST_SOURCE) == after.pop(v3.TEST_WITNESS) == v3.OLD_TEST_SHA
    assert before == after and len(before) == 1250
    restored = json.loads(body)
    restored.pop("historicalTestRefs")
    restored.pop("currentSourceToolingRefs")
    restored["authorityContractVersion"] = "oba-oa1-registered-authority-v2"
    restored["authorityIndexSha256"] = v3.v2.V2_INDEX
    assert restored == json.loads((ROOT / v3.EVIDENCE / "v2/contract.json").read_bytes())
    v3.source_tooling(ROOT)


@pytest.mark.parametrize("mutation", ["missing", "changed", "alias"])
def test_new_witness_actual_python_preaccess_and_preservation(context, mutation, monkeypatch):
    from open_building_analytics.minimum_oa import gate
    from open_building_analytics.minimum_oa.errors import MinimumOaError

    monkeypatch.setattr(gate, "_roots", lambda: (context, context / "rules/openfdd/oa-1/card.yaml"))
    gate.ensure_available()
    path = context / v3.TEST_WITNESS
    body = path.read_bytes()
    if mutation == "changed":
        path.write_bytes(body + b"\n")
    else:
        path.unlink()
        if mutation == "alias":
            other = context / "same-hash-oa-witness"
            other.write_bytes(body)
            path.symlink_to(other)
            assert path.read_bytes() == body
    with pytest.raises(REFUSALS):
        v3.v2.resources(context)
    with pytest.raises(MinimumOaError) as caught:
        gate.ensure_available()
    assert caught.value.code == "profile_unavailable"


def test_runtime_omits_current_test_but_authoring_rejects_missing_source(context, monkeypatch):
    from open_building_analytics.minimum_oa import gate

    monkeypatch.setattr(gate, "_roots", lambda: (context, context / "rules/openfdd/oa-1/card.yaml"))
    (context / v3.TEST_SOURCE).unlink()
    assert len(v3.v2.resources(context)) == 1251
    gate.ensure_available()
    with pytest.raises(REFUSALS):
        validate(context)


def test_tooling_unknown_hash_is_not_a_generic_cfg_test_exemption(context):
    path = context / v3.TEST_SOURCE
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="source-tooling hash"):
        v3.source_tooling(context)
