"""Independent exact-document negatives; no canonical apply, native snapshot write or science."""

from copy import deepcopy
import json
import shutil
from pathlib import Path

import pytest

from scripts.chilled_water.custody import before_chilled_water
from scripts.chilled_water.schema_migration import canonical
from scripts.joint_schema_custody import RAW_AFTER, RAW_BEFORE, before_joint_schema, witness
from scripts.chilled_water.recut import EVIDENCE, MEMBERS, OLD_CONTRACT, resources, sha, snapshots
from scripts.chilled_water.recut_write import proposal, write_reviewed
from scripts.chilled_water.prepare_resources import prepare

ROOT = Path(__file__).resolve().parents[2]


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


def test_proposal_changes_exactly_two_of_same_933_and_only_contract_pins():
    before, outputs, ledger = proposal(ROOT)
    assert len(before) == ledger["authorityMembers"] == 933
    assert {row["path"] for row in ledger["changedAuthority"]} == set(MEMBERS)
    contract, authority = snapshots(ROOT)
    old = json.loads((ROOT / EVIDENCE / "registered-v1/contract.json").read_bytes())
    new = json.loads(contract)
    assert new["caseIds"] == old["caseIds"] and len(new["caseIds"]) == 66
    old["authorityIndexSha256"] = sha(authority)
    old["authorityContractVersion"] = "oba-chw1-registered-authority-v2"
    assert old == new
    assert len(outputs) == 10
    for name, body in outputs.items():
        if not name.endswith(("contract.json", "authority-index.json")):
            assert (ROOT / name).read_bytes().replace(
                OLD_CONTRACT.encode(), sha(contract).encode()
            ) == body


def test_bad_review_hashes_cannot_write_even_a_native_snapshot():
    existing = {
        path: path.read_bytes()
        for path in ROOT.glob("packages/**/chilled_water/source/_generated/*.json")
    }
    with pytest.raises(ValueError, match="explicitly reviewed"):
        write_reviewed(ROOT, plan_sha="0" * 64, contract_sha="0" * 64, authority_sha="0" * 64)
    assert all(path.read_bytes() == body for path, body in existing.items())
    assert not (ROOT / EVIDENCE / "applied-v2").exists()


def test_historical_preparation_keeps_registered_v1_default_until_reviewed_apply():
    _, contract, authority, _, _ = prepare(ROOT)
    assert sha(contract) == OLD_CONTRACT
    assert authority == (ROOT / EVIDENCE / "registered-v1/authority-index.json").read_bytes()


@pytest.mark.parametrize(
    "member", ["spec/rule-card.schema.json", "rules/openfdd/chw-1/notes.md", "unrelated"]
)
def test_same_value_lexical_or_unrelated_member_edit_still_refuses(tmp_path, member):
    before, _, _ = proposal(ROOT)
    for name, body in before.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    shutil.copytree(ROOT / EVIDENCE, tmp_path / EVIDENCE)
    name = member if member != "unrelated" else next(name for name in before if name not in MEMBERS)
    path = tmp_path / name
    original = path.read_bytes()
    path.write_bytes(original + b"\n")
    if member == "spec/rule-card.schema.json":
        assert json.loads(original) == json.loads(path.read_bytes())
    with pytest.raises(ValueError, match="Unreviewed recut member|Unrelated immutable"):
        resources(tmp_path)
