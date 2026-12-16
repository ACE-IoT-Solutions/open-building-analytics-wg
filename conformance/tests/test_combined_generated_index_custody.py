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
