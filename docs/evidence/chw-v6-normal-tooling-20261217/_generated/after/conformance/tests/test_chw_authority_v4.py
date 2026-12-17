"""Portable-test metadata only; no native/scientific evaluator or package build."""

import json
from pathlib import Path

import pytest

from conformance.tests.chw_authority_v4_support import (
    ANCHOR_LEDGER,
    before_chw_v4_build_hook,
    current_context,
    restore_v4_context,
)
from scripts.chilled_water import authority_v4 as v4
from scripts.chilled_water.prepare_resources import prepare

ROOT = Path(__file__).resolve().parents[2]
REFUSALS: tuple[type[Exception], ...] = (ValueError, OSError)


@pytest.fixture
def context(tmp_path):
    return restore_v4_context(current_context(tmp_path))


def test_one_member_move_and_exact_contract_inverse(context):
    old_body = (ROOT / v4.EVIDENCE / "v3/authority-index.json").read_bytes()
    before = {r["path"]: r["sha256"] for r in json.loads(old_body)["files"]}
    body, index = v4.snapshots(ROOT)
    after = {r["path"]: r["sha256"] for r in json.loads(index)["files"]}
    assert len(before) == len(after) == 933
    assert before.pop(v4.TEST_SOURCE) == after.pop(v4.TEST_WITNESS) == v4.OLD_TEST_SHA
    assert before == after and len(before) == 932
    restored = json.loads(body)
    assert restored.pop("historicalTestRefs")[0]["originalPath"] == v4.TEST_SOURCE
    assert restored.pop("currentSourceToolingRefs")[0]["sha256"] == v4.NEW_TEST_SHA
    restored["authorityContractVersion"] = "oba-chw1-registered-authority-v3"
    restored["authorityIndexSha256"] = v4.v3.V3_INDEX
    assert restored == json.loads((ROOT / v4.EVIDENCE / "v3/contract.json").read_bytes())
    v4.source_tooling(context)


def test_preparation_and_cfg_test_only_source(context):
    resources, body, index, _, ledger = prepare(context)
    assert len(resources) == 933 and v4.v3.sha(body) == v4.CONTRACT_SHA
    assert v4.v3.sha(index) == v4.INDEX_SHA and ledger["noEvaluatorExecution"] is True
    assert (
        b"#[cfg(test)]\nmod chw1_candidate;"
        in (ROOT / "packages/rust/crates/oba-rules/src/lib.rs").read_bytes()
    )


@pytest.mark.parametrize("name", [v4.TEST_WITNESS, v4.v3.SCHEMA_WITNESS])
@pytest.mark.parametrize("mutation", ["missing", "changed", "alias"])
def test_both_historical_alias_boundaries_at_actual_python_preaccess(context, name, mutation):
    from open_building_analytics.chilled_water import gate
    from open_building_analytics.chilled_water.errors import ChilledWaterError

    context = current_context(context)
    gate._ensure_at_root(context)
    path = context / name
    body = path.read_bytes()
    if mutation == "changed":
        path.write_bytes(body + b"\n")
    else:
        path.unlink()
        if mutation == "alias":
            other = context / "same-hash-internal-witness"
            other.write_bytes(body)
            path.symlink_to(other)
            assert path.read_bytes() == body
    from scripts.chilled_water import authority_v6

    with pytest.raises(REFUSALS):
        authority_v6.resources(context)
    with pytest.raises(ChilledWaterError) as caught:
        gate._ensure_at_root(context)
    assert caught.value.code == "profile_unavailable"


def test_live_test_is_source_guard_not_installed_runtime_resource(context):
    from scripts.chilled_water import authority_v6
    from open_building_analytics.chilled_water import gate

    context = current_context(context)
    (context / v4.TEST_SOURCE).unlink()
    assert len(authority_v6.resources(context)) == 933
    gate._ensure_at_root(context)
    with pytest.raises(REFUSALS):
        authority_v6.source_tooling(context)
    with pytest.raises(REFUSALS):
        prepare(context)


def test_unknown_tooling_and_epoch_do_not_fall_back(context):
    path = context / v4.TEST_SOURCE
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="source-tooling hash"):
        v4.source_tooling(context)
    (context / v4.v3.NATIVE[1] / "source/_generated/contract.json").write_bytes(b"{}\n")
    with pytest.raises(ValueError, match="Unknown CHW registered authority"):
        prepare(context)


def test_exact_source_inverse_leaves_unknown_mutations_visible():
    for name, record in json.loads(ANCHOR_LEDGER.read_bytes()).items():
        body = (
            ROOT / "docs/evidence/chw-v6-normal-tooling-20261217/_generated/v4-source" / name
        ).read_bytes()
        assert v4.v3.sha(body) == record["afterSha256"]
        assert before_chw_v4_build_hook(name, body) == (ROOT / record["preimagePath"]).read_bytes()
        assert before_chw_v4_build_hook(name, body + b"\n") == body + b"\n"
