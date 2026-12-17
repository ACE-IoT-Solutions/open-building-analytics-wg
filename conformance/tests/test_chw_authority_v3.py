"""Authority migration and rejection mechanics only; no native evaluator calls."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import jsonschema
import pytest

from scripts.chilled_water import authority_v3 as v3
from scripts.chilled_water.prepare_resources import prepare, write_snapshots
from scripts.chilled_water.recut import QUALIFIED
from scripts.chilled_water.validate import metadata_paths

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def context(tmp_path):
    _, index = v3.snapshots(ROOT)
    paths = set(metadata_paths(ROOT))
    paths.update(ROOT / row["path"] for row in json.loads(index)["files"])
    paths.update((ROOT / v3.EVIDENCE / "v2").glob("*.json"))
    paths.update(path for path in (ROOT / QUALIFIED).rglob("*") if path.is_file())
    for directory in v3.NATIVE:
        paths.update((ROOT / directory / "source/_generated").glob("*.json"))
    for path in paths:
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    from conformance.tests.chw_authority_v4_support import restore_v3_context

    return restore_v3_context(tmp_path)


def test_exact_v2_to_v3_moves_only_the_schema_member():
    old_contract, old_index = v3.v2(ROOT)
    contract, index = v3.snapshots(ROOT)
    before = {row["path"]: row["sha256"] for row in old_index["files"]}
    after = {row["path"]: row["sha256"] for row in json.loads(index)["files"]}
    assert len(before) == len(after) == 933
    assert after.pop(v3.SCHEMA_WITNESS) == before.pop(v3.LIVE_SCHEMA) == v3.SCHEMA_SHA
    assert after == before and len(after) == 932
    restored = deepcopy(json.loads(contract))
    reference = restored.pop("historicalAuthoringSchemaRef")
    assert reference["path"] == v3.SCHEMA_WITNESS
    assert reference["sha256"] == v3.SCHEMA_SHA
    assert reference["originalPath"] == v3.LIVE_SCHEMA
    restored["authorityIndexSha256"] = old_contract["authorityIndexSha256"]
    restored["authorityContractVersion"] = old_contract["authorityContractVersion"]
    assert restored == old_contract


def test_all933_actual_bytes_close_without_a_live_global_schema(context):
    (context / v3.LIVE_SCHEMA).unlink()
    current = v3.resources(context)
    assert len(current) == 933 and v3.LIVE_SCHEMA not in current
    assert v3.sha(current[v3.SCHEMA_WITNESS]) == v3.SCHEMA_SHA


@pytest.mark.parametrize("mutation", ["missing", "changed", "symlink"])
def test_historical_witness_is_a_real_required_resource(context, mutation):
    witness = context / v3.SCHEMA_WITNESS
    if mutation == "changed":
        witness.write_bytes(witness.read_bytes() + b"\n")
    else:
        witness.unlink()
        if mutation == "symlink":
            witness.symlink_to(context / v3.LIVE_SCHEMA)
    with pytest.raises(ValueError):
        v3.resources(context)


@pytest.mark.parametrize(
    "name",
    [
        "spec/chw-low-delta/v1/request.schema.json",
        "packages/python/src/open_building_analytics/chilled_water/native.py",
        "rules/openfdd/chw-1/native-vectors/healthy/request.json",
    ],
)
def test_relevant_schema_helper_and_independent_input_still_fail_closed(context, name):
    path = context / name
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Immutable CHW authority changed"):
        v3.resources(context)


def test_unknown_frozen_preimage_is_not_migrated(context):
    path = context / v3.EVIDENCE / "v2/contract.json"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Frozen authority-v2 preimage"):
        v3.snapshots(context)


def test_actual_current_authoring_schema_remains_a_separate_gate(context):
    # This valid JSON Schema rejects every card. Authority bytes remain unchanged,
    # while normal live authoring validation must reject the current CHW card.
    path = context / v3.LIVE_SCHEMA
    path.write_text(
        json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "not": {}})
    )
    assert len(v3.resources(context)) == 933
    with pytest.raises(jsonschema.ValidationError):
        v3.prepared(context)


def test_current_v3_resource_assembly_and_original_qualification_are_exact(context):
    resources, contract, index, qualified, ledger = prepare(context)
    assert len(resources) == 933 and ledger["noEvaluatorExecution"] is True
    assert v3.sha(contract) == v3.V3_CONTRACT and v3.sha(index) == v3.V3_INDEX
    assert set(qualified) == set(json.loads(contract)["mutableQualificationFiles"])
    assert ledger["originalV1V2ProofPreserved"] is True


def test_unknown_native_version_and_historical_writer_do_not_fall_back(context):
    with pytest.raises(ValueError, match="Historical snapshot writer"):
        write_snapshots(context)
    path = context / v3.NATIVE[1] / "source/_generated/contract.json"
    path.write_bytes(b"{}\n")
    with pytest.raises(ValueError, match="Unknown CHW registered authority"):
        prepare(context)


def test_actual_python_gate_rejects_internal_same_hash_witness_alias(context):
    from open_building_analytics.chilled_water import gate
    from open_building_analytics.chilled_water.errors import ChilledWaterError

    from conformance.tests.chw_authority_v4_support import current_context

    context = current_context(context)
    gate._ensure_at_root(context)
    witness = context / v3.SCHEMA_WITNESS
    alias = context / "same-hash-internal-witness.json"
    alias.write_bytes(witness.read_bytes())
    witness.unlink()
    witness.symlink_to(alias)
    assert v3.sha(witness.read_bytes()) == v3.SCHEMA_SHA
    with pytest.raises(ChilledWaterError) as caught:
        gate._ensure_at_root(context)
    assert caught.value.code == "profile_unavailable"
