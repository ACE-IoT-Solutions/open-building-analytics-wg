"""V6 metadata/source-only controls; never invoke a native scientific API."""

import json
from pathlib import Path

import pytest

from conformance import chilled_water as chw
from conformance.tests.chw_authority_v4_support import current_context, restore_v4_context
from scripts.chilled_water import authority_v4, authority_v6 as v6
from scripts.chilled_water.prepare_resources import prepare

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def context(tmp_path):
    return current_context(tmp_path)


def test_exact_v6_assembly_and_unchanged_66(context):
    resources, body, index, qualified, ledger = prepare(context)
    assert len(resources) == 933 and v6.v4.v3.sha(body) == v6.CONTRACT_SHA
    assert v6.v4.v3.sha(index) == v6.INDEX_SHA and ledger["noEvaluatorExecution"]
    contract = json.loads(body)
    old_body, old_index = authority_v4.snapshots(ROOT)
    old = {r["path"]: r["sha256"] for r in json.loads(old_index)["files"]}
    current = {r["path"]: r["sha256"] for r in json.loads(index)["files"]}
    assert old.keys() == current.keys()
    assert {name for name in old if old[name] != current[name]} == v6.METADATA
    assert contract["caseIds"] == json.loads(old_body)["caseIds"]
    assert len(contract["caseIds"]) == 66
    registry = json.loads(qualified["spec/evaluation-profiles/registry.json"])
    assert registry["profiles"][chw.PROFILE]["sha256"] == chw.QUALIFIED[chw.MANIFEST]


def test_exact_old_v4_still_prepares_in_explicit_context(context):
    restore_v4_context(context)
    _, body, index, _, _ = prepare(context)
    assert v6.v4.v3.sha(body) == authority_v4.CONTRACT_SHA
    assert v6.v4.v3.sha(index) == authority_v4.INDEX_SHA


@pytest.mark.parametrize("mutation", ["contract", "index", "mirror", "tooling", "authority"])
def test_unknown_v6_bytes_fail_closed(context, mutation):
    prefix = v6.v4.v3.NATIVE[0] / "source/_generated"
    target = {
        "contract": prefix / "contract.json",
        "index": prefix / "authority-index.json",
        "mirror": v6.v4.v3.NATIVE[1] / "source/_generated/contract.json",
        "tooling": Path(v6.PUBLIC_TEST),
        "authority": Path("rules/openfdd/chw-1/native-vectors/healthy/expected.json"),
    }[mutation]
    path = context / target
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError):
        prepare(context)


def test_registry_foreign_addition_cannot_qualify_own_chw(context):
    registry_path = context / "spec/evaluation-profiles/registry.json"
    registry = json.loads(registry_path.read_bytes())
    original = registry["profiles"][chw.PROFILE]
    registry["profiles"]["test-foreign-profile"] = dict(original)
    registry_path.write_text(json.dumps(registry))
    # No whole-registry byte pin; current own reference and exact card still bind.
    card = json.loads((context / chw.CARD).read_bytes())
    assert chw.capability(context, card, "python", original)["status"] == "implemented"
    registry["profiles"][chw.PROFILE] = {**original, "sha256": "0" * 64}
    registry_path.write_text(json.dumps(registry))
    with pytest.raises(ValueError, match="own qualification reference"):
        chw.capability(context, card, "python", original)


def test_foreign_qualified_profile_never_enables_metadata_only_chw(context):
    from scripts.chilled_water.admission import unavailable_bytes

    for name, body in unavailable_bytes(ROOT).items():
        (context / name).write_bytes(body)
    registry_path = context / "spec/evaluation-profiles/registry.json"
    registry = json.loads(registry_path.read_bytes())
    registry["profiles"]["foreign-qualified"] = {
        "path": chw.MANIFEST,
        "sha256": chw.QUALIFIED[chw.MANIFEST],
    }
    registry_path.write_text(json.dumps(registry))
    card = json.loads((context / chw.CARD).read_bytes())
    with pytest.raises(ValueError, match="metadata-only"):
        chw.capability(context, card, "python", registry["profiles"][chw.PROFILE])
