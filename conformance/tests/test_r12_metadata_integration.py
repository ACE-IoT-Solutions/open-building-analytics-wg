"""Exercise installed source helpers against frozen metadata proposals, without R."""

import gzip
import json
from pathlib import Path
import shutil

from scripts.r12_card_custody import EVIDENCE, preserves_metadata
from scripts.r12_schema_admission import before_r12_schema

ROOT = Path(__file__).resolve().parents[2]


def test_exact22_metadata_transitions_and_science_mutations(tmp_path):
    evidence = ROOT / EVIDENCE
    target = tmp_path / EVIDENCE
    shutil.copytree(evidence, target)
    rows = json.loads((target / "proposal.json").read_bytes())["records"]
    assert len(rows) == 22
    for row in rows:
        name = row["path"]
        dest = tmp_path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((target / "before" / name).read_bytes())
        assert not preserves_metadata(tmp_path, name, row["beforeSha256"])
        approved = (target / "proposed" / name).read_bytes()
        dest.write_bytes(approved)
        assert preserves_metadata(tmp_path, name, row["beforeSha256"])
        assert not preserves_metadata(tmp_path, name, "0" * 64)
        dest.write_bytes(approved + b" ")
        assert not preserves_metadata(tmp_path, name, row["beforeSha256"])
        if name.endswith("card.yaml"):
            card = json.loads(approved)
            card["parameters"][0]["default"] = 999999
            dest.write_text(json.dumps(card))
            assert not preserves_metadata(tmp_path, name, row["beforeSha256"])


def test_schema_inverse_preserves_unknown_full_document_changes():
    evidence = ROOT / "docs/evidence/r12-schema-admission-proposal-20261217/_generated"
    before = json.loads((evidence / "rule-card-before.json").read_bytes())
    after = json.loads(gzip.decompress((evidence / "rule-card-proposed.json.gz").read_bytes()))
    assert before_r12_schema(after, ROOT) == before
    after["description"] = "unreviewed change"
    assert before_r12_schema(after, ROOT) == after
