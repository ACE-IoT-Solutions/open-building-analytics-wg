"""Production must verify frozen APAR bytes without unpublished Git ancestors."""

import json
from pathlib import Path

import pytest

from packages.sql.tools import prepare_apar_artifact as producer

ROOT = Path(__file__).resolve().parents[3]
AUTHORITY_MEMBER = "docs/evidence/apar-axon-private-source-20261216/_generated/cases351.json"


@pytest.mark.parametrize("tampered", [False, True])
def test_production_uses_committed_authority_and_still_rejects_changed_bytes(
    monkeypatch, tmp_path, tampered
):
    original_blob = producer.blob

    def published_blob(root, ref, path):
        assert ref != producer.ORIGINAL, "Production cannot require the unpublished ancestor"
        raw = original_blob(root, ref, path)
        return raw + b"\n" if tampered and path == AUTHORITY_MEMBER else raw

    monkeypatch.setattr(producer, "blob", published_blob)
    destination = tmp_path / "artifact"
    if tampered:
        with pytest.raises(ValueError, match="Original APAR authority differs"):
            producer.produce(ROOT, "HEAD", destination, False, production=True)
        assert not (destination / "apar/_artifact.json").exists()
    else:
        producer.produce(ROOT, "HEAD", destination, False, production=True)
        metadata = json.loads((destination / "apar/source-provenance.json").read_text())
        assert metadata["production"] is True
        assert metadata["privatePositive"] is False
        assert metadata["originalAuthority"] == producer.ORIGINAL
