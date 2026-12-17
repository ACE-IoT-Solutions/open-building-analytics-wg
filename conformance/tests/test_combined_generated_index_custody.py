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
    assert len(previous["rules"]) == 116 and len(current["rules"]) == 118
    assert [
        row for row in current["rules"] if row["id"] not in {"openfdd.oa-1", "openfdd.chw-1"}
    ] == previous["rules"]
    path = tmp_path / "rules/index.yaml"
    path.parent.mkdir()
    path.write_bytes(before)
    assert preserves_generated_index(tmp_path, "rules/index.yaml", ORIGINAL)
    path.write_bytes((ROOT / "rules/index.yaml").read_bytes() + b" ")
    assert json.loads(path.read_bytes()) == current
    assert not preserves_generated_index(tmp_path, "rules/index.yaml", ORIGINAL)
