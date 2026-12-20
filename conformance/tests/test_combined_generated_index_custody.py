"""A generated-index refresh must never exempt arbitrary historical changes."""

import hashlib
import json
from pathlib import Path

import pytest

from scripts.schedule_runtime_metadata import preserves_generated_index

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/evidence/combined-generated-index-20261216"
ORIGINAL = "326cf123f418067546d69ae80dbff83b4729680db69ec52512b3de1678236b55"


def test_original_bytes_and_only_exact_current_postimage_are_preserved():
    assert (
        hashlib.sha256((EVIDENCE / "_generated/preimage-index.yaml").read_bytes()).hexdigest()
        == ORIGINAL
    )
    assert preserves_generated_index(ROOT, "rules/index.yaml", ORIGINAL)
    assert not preserves_generated_index(ROOT, "rules/index.yaml", "forged")
    assert not preserves_generated_index(ROOT, "rules/index.yaml ", ORIGINAL)
    assert not preserves_generated_index(ROOT, "rules/foreign/card.yaml", ORIGINAL)


@pytest.mark.parametrize("field", ["title", "revision", "status", "path", "vectorCount"])
def test_unknown_generated_index_changes_still_fail(tmp_path, field):
    document = json.loads((ROOT / "rules/index.yaml").read_bytes())
    document["rules"][0][field] = "unreviewed"
    path = tmp_path / "rules/index.yaml"
    path.parent.mkdir()
    path.write_text(json.dumps(document))
    assert not preserves_generated_index(tmp_path, "rules/index.yaml", ORIGINAL)


def test_chw_transition_keeps_all_116_previous_rows_and_exact_postimage(tmp_path):
    before = (
        ROOT / "docs/evidence/chw1-spec06-metadata-20261216/_generated/preimages/rules/index.yaml"
    ).read_bytes()
    assert hashlib.sha256(before).hexdigest() == (
        "2ee7ba5a476b7842c2769c45bd2c37cd1114780ab7cecf11085c98e00b3a3c0a"
    )
    current = json.loads((ROOT / "rules/index.yaml").read_bytes())
    previous = json.loads(before)
    from conformance.tests.later_admission_support import admitted_cards
    from conformance.tests.cw_primary_history_support import preceding_cards

    later = set(admitted_cards(ROOT))
    cw = [
        ROOT / "rules/openfdd" / name / "card.yaml" for name in ("cw-apr-1", "cw-fan-1", "cw-opt-1")
    ]
    assert preceding_cards(ROOT, cw) == []
    later.update(path.relative_to(ROOT).as_posix() for path in cw)
    projected = [dict(row) for row in current["rules"] if row["path"] not in later]
    from scripts.r_screening_admission import before_card
    from scripts import r12_card_custody as r12

    proposal = r12.safe_file(ROOT, r12.EVIDENCE / "proposal.json")
    assert hashlib.sha256(proposal).hexdigest() == r12.PROPOSAL_SHA
    r12_members = {row["path"] for row in json.loads(proposal)["records"]}

    for row in projected:
        body = (ROOT / row["path"]).read_bytes()
        if row["path"] in r12_members:
            body = r12.historical_bytes(ROOT, row["path"])
        card = json.loads(before_card(ROOT, row["path"], body))
        assert row["revision"] == json.loads((ROOT / row["path"]).read_bytes())["revision"]
        row["revision"] = card["revision"]
    assert len(previous["rules"]) == 116 and len(projected) == 118
    assert [
        row for row in projected if row["id"] not in {"openfdd.oa-1", "openfdd.chw-1"}
    ] == previous["rules"]
    path = tmp_path / "rules/index.yaml"
    path.parent.mkdir()
    path.write_bytes(before)
    assert preserves_generated_index(tmp_path, "rules/index.yaml", ORIGINAL)
    path.write_bytes((ROOT / "rules/index.yaml").read_bytes() + b" ")
    assert json.loads(path.read_bytes()) == current
    assert not preserves_generated_index(tmp_path, "rules/index.yaml", ORIGINAL)
