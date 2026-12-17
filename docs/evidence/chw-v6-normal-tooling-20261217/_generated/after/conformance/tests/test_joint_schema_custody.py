"""Independent exact-document negatives; no canonical apply, native snapshot write or science."""

from copy import deepcopy
import json
import shutil
from pathlib import Path

import pytest

from scripts.chilled_water.custody import before_chilled_water
from scripts.chilled_water.schema_migration import canonical
from scripts.joint_schema_custody import RAW_AFTER, RAW_BEFORE, before_joint_schema, witness
from scripts.chilled_water.recut import (
    EVIDENCE,
    MEMBERS,
    NATIVE,
    OLD_CONTRACT,
    prepared,
    resources,
    sha,
    snapshots,
)
from scripts.chilled_water.validate import metadata_paths
from scripts.chilled_water.admission import PREIMAGES, unavailable_bytes
from scripts.chilled_water.prepare_resources import EVIDENCE as ORIGINAL_EVIDENCE
from scripts.chilled_water.recut_write import proposal, write_reviewed
from scripts.chilled_water.prepare_resources import prepare

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def old_context(tmp_path):
    # Keep the entire exact historical source context, not an old-state assumption
    # about the currently installed physical root after a legitimate v2 apply.
    context = tmp_path / "old-root"
    context.mkdir()
    paths = set(metadata_paths(ROOT))
    paths.update(ROOT / PREIMAGES / name for name in unavailable_bytes(ROOT))
    paths.update(
        ROOT / ORIGINAL_EVIDENCE / "prototype-v3/python" / name
        for name in ("contract.json", "authority-index.json")
    )
    paths.update(
        path
        for path in (ROOT / ORIGINAL_EVIDENCE / "qualified-postimages").rglob("*")
        if path.is_file()
    )
    index = json.loads((ROOT / EVIDENCE / "registered-v1/authority-index.json").read_bytes())
    paths.update(ROOT / row["path"] for row in index["files"])
    for path in (ROOT / EVIDENCE).rglob("*"):
        if path.is_file() and "applied-v2" not in path.relative_to(ROOT / EVIDENCE).parts:
            paths.add(path)
    for path in paths:
        target = context / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    # Restore the separately pinned three later0.7 metadata members too.
    from scripts.chilled_water.authority_v6 import HISTORY, METADATA
    from scripts.chilled_water import authority_v4

    _, v4_index = authority_v4.snapshots(ROOT)
    old_pins = {row["path"]: row["sha256"] for row in json.loads(v4_index)["files"]}
    for name in METADATA:
        body = (ROOT / HISTORY / name).read_bytes()
        assert sha(body) == old_pins[name]
        (context / name).write_bytes(body)
    # Restore exact old two raw resources and ten native/source preimages only.
    for name, (old, _, old_sha, _) in MEMBERS.items():
        body = (ROOT / EVIDENCE / "witnesses" / old).read_bytes()
        assert sha(body) == old_sha
        (context / name).write_bytes(body)
    pins = json.loads((ROOT / EVIDENCE / "native-v1-preimages.json").read_bytes())
    assert len(pins) == 10
    for name, expected in pins.items():
        body = (ROOT / EVIDENCE / "native-v1-preimages" / name).read_bytes()
        assert sha(body) == expected
        target = context / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    from scripts.chilled_water import authority_v4

    body = (ROOT / authority_v4.TEST_WITNESS).read_bytes()
    assert sha(body) == authority_v4.OLD_TEST_SHA
    (context / authority_v4.TEST_SOURCE).write_bytes(body)
    return context


def test_actual_physical_snapshot_epoch_is_exact_v1_v2_v3_or_reviewed_v4():
    current = (ROOT / NATIVE[0] / "source/_generated/contract.json").read_bytes()
    from scripts.chilled_water import authority_v6

    if sha(current) == authority_v6.CONTRACT_SHA:
        # Later exact epoch owns its complete pair/resources; original inverse
        # assertions below remain bound to their historical physical contexts.
        contract, index = authority_v6.pair(ROOT)
        authority_v6.source_tooling(ROOT)
        assert len(authority_v6.resources(ROOT)) == 933
        assert len(contract["caseIds"]) == 66
        assert contract["authorityIndexSha256"] == authority_v6.INDEX_SHA
        _, body, authority, _, ledger = prepare(ROOT)
        assert sha(body) == authority_v6.CONTRACT_SHA
        assert sha(authority) == authority_v6.INDEX_SHA
        assert ledger["immutableAuthorityFiles"] == 933
        return
    if sha(current) == OLD_CONTRACT:
        expected = (ROOT / EVIDENCE / "registered-v1/contract.json").read_bytes()
        authority = (ROOT / EVIDENCE / "registered-v1/authority-index.json").read_bytes()
        for row in json.loads(authority)["files"]:
            assert sha((ROOT / row["path"]).read_bytes()) == row["sha256"]
    else:
        from scripts.chilled_water import authority_v3, authority_v4

        current_v4 = sha(current) == authority_v4.CONTRACT_SHA
        current_v3 = sha(current) == authority_v3.V3_CONTRACT or current_v4
        current_snapshots = (
            authority_v4.snapshots
            if current_v4
            else (authority_v3.snapshots if current_v3 else snapshots)
        )
        current_prepared = (
            authority_v4.prepared
            if current_v4
            else (authority_v3.prepared if current_v3 else prepared)
        )
        expected, authority = current_snapshots(ROOT)
        assert current == expected
        _, _, _, _, ledger = current_prepared(ROOT)
        assert ledger["immutableAuthorityFiles"] == 933
        pins = json.loads((ROOT / EVIDENCE / "native-v1-preimages.json").read_bytes())
        for name, digest in pins.items():
            if name.endswith(("contract.json", "authority-index.json")):
                continue
            before = (ROOT / EVIDENCE / "native-v1-preimages" / name).read_bytes()
            assert sha(before) == digest
            anchor = authority_v3.V3_CONTRACT if current_v4 else sha(expected)
            restored = before.replace(OLD_CONTRACT.encode(), anchor.encode())
            if current_v3 and name == "conformance/chilled_water.py":
                restored = restored.replace(
                    b'            "scripts/chilled_water/prepare_resources.py",\n',
                    b'            "scripts/chilled_water/prepare_resources.py",\n'
                    b'            "scripts/chilled_water/authority_v3.py",\n'
                    b'            "scripts/chilled_water/recut.py",\n',
                )
            if current_v3 and name.endswith("chilled_water/gate.py"):
                # Preserve the exact previously reviewed anchor-only preimage; the
                # following source epoch adds the witness-only physical alias guard.
                restored_gate = (
                    ROOT / authority_v3.EVIDENCE / "python-gate-before-witness-symlink.py"
                )
                assert restored_gate.read_bytes() == restored
                restored = (
                    restored.replace(
                        b"def _resource(root, relative):",
                        b"def _resource(root, relative, *, no_symlinks=False):",
                    )
                    .replace(
                        b"    return (root / path).read_bytes()",
                        b"    if no_symlinks:\n        target = root.resolve()\n"
                        b"        for part in path.parts:\n            target = target / part\n"
                        b"            if target.is_symlink():\n"
                        b'                raise ValueError("Historical schema witness must not borrow a symlink target")\n'
                        b"    return (root / path).read_bytes()",
                    )
                    .replace(
                        b'            if path in seen or _sha(_resource(root, path)) != item["sha256"]:',
                        b'            witness = path == contract["historicalAuthoringSchemaRef"]["path"]\n'
                        b'            if path in seen or _sha(_resource(root, path, no_symlinks=witness)) != item["sha256"]:',
                    )
                )
            from conformance.tests.oa_authority_v2_support import before_oa_build_hook

            from conformance.tests.chw_authority_v4_support import before_chw_v4_build_hook

            normalized = before_chw_v4_build_hook(name, (ROOT / name).read_bytes())
            assert before_oa_build_hook(name, normalized) == restored
    for directory in NATIVE:
        assert (ROOT / directory / "source/_generated/contract.json").read_bytes() == expected
        assert (
            ROOT / directory / "source/_generated/authority-index.json"
        ).read_bytes() == authority


def test_full_exact_joint_inverse_preserves_existing_historical_chain():
    old = witness("rule-card-before.json", RAW_BEFORE)
    new = witness("rule-card-proposed.json", RAW_AFTER)
    original = deepcopy(new)
    assert before_joint_schema(new) == old
    assert new == original
    assert before_joint_schema(old) == old
    assert canonical(before_chilled_water(new)) == (
        "85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778"
    )


@pytest.mark.parametrize("mutation", ["foreign", "r-path", "r-status", "axon-path", "reverse"])
def test_unknown_schema_change_cannot_be_projected_into_historical_authority(mutation):
    changed = witness("rule-card-proposed.json", RAW_AFTER)
    if mutation == "foreign":
        changed["description"] = "unreviewed scientific schema edit"
    elif mutation.startswith("r-"):
        record = changed["allOf"][0]["else"]["else"]["then"]["properties"]["implementations"][
            "properties"
        ]["r"]["anyOf"][1]["properties"]
        record["path" if mutation == "r-path" else "status"] = {"const": "wrong"}
    elif mutation == "axon-path":
        record = changed["allOf"][0]["else"]["else"]["else"]["allOf"][1]["then"]["allOf"][0][
            "then"
        ]["properties"]["implementations"]["properties"]["axon"]["anyOf"][1]["properties"]
        record["path"] = {"const": "wrong"}
    else:
        changed["allOf"][-1]["then"]["properties"]["id"]["enum"].append("foreign.rule")
    assert before_joint_schema(changed) == changed
    assert before_chilled_water(changed) == changed
    assert canonical(changed) != "85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778"


def test_proposal_changes_exactly_two_of_same_933_and_only_contract_pins(old_context):
    before, outputs, ledger = proposal(old_context)
    assert len(before) == ledger["authorityMembers"] == 933
    assert {row["path"] for row in ledger["changedAuthority"]} == set(MEMBERS)
    contract, authority = snapshots(old_context)
    old = json.loads((old_context / EVIDENCE / "registered-v1/contract.json").read_bytes())
    new = json.loads(contract)
    assert new["caseIds"] == old["caseIds"] and len(new["caseIds"]) == 66
    old["authorityIndexSha256"] = sha(authority)
    old["authorityContractVersion"] = "oba-chw1-registered-authority-v2"
    assert old == new
    assert len(outputs) == 10
    for name, body in outputs.items():
        if not name.endswith(("contract.json", "authority-index.json")):
            assert (old_context / name).read_bytes().replace(
                OLD_CONTRACT.encode(), sha(contract).encode()
            ) == body


def test_bad_review_hashes_cannot_write_even_a_native_snapshot(old_context):
    existing = {
        path: path.read_bytes()
        for path in old_context.glob("packages/**/chilled_water/source/_generated/*.json")
    }
    with pytest.raises(ValueError, match="explicitly reviewed"):
        write_reviewed(
            old_context, plan_sha="0" * 64, contract_sha="0" * 64, authority_sha="0" * 64
        )
    assert all(path.read_bytes() == body for path, body in existing.items())
    assert not (old_context / EVIDENCE / "applied-v2").exists()


def test_historical_preparation_keeps_registered_v1_default_until_reviewed_apply(old_context):
    _, contract, authority, _, _ = prepare(old_context)
    assert sha(contract) == OLD_CONTRACT
    assert authority == (old_context / EVIDENCE / "registered-v1/authority-index.json").read_bytes()


@pytest.mark.parametrize(
    "member", ["spec/rule-card.schema.json", "rules/openfdd/chw-1/notes.md", "unrelated"]
)
def test_same_value_lexical_or_unrelated_member_edit_still_refuses(tmp_path, old_context, member):
    before, _, _ = proposal(old_context)
    for name, body in before.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    shutil.copytree(old_context / EVIDENCE, tmp_path / EVIDENCE, dirs_exist_ok=True)
    name = member if member != "unrelated" else next(name for name in before if name not in MEMBERS)
    path = tmp_path / name
    original = path.read_bytes()
    path.write_bytes(original + b"\n")
    if member == "spec/rule-card.schema.json":
        assert json.loads(original) == json.loads(path.read_bytes())
    with pytest.raises(ValueError, match="Unreviewed recut member|Unrelated immutable"):
        resources(tmp_path)
