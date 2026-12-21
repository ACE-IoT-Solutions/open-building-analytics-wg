"""VPACC production uses published byte-identical primitive authority."""

import json
from pathlib import Path

import pytest

from packages.sql.tools import prepare_vpacc_artifact as producer

ROOT = Path(__file__).resolve().parents[3]
PRIMITIVE = "packages/sql/unitary_fcu/primitives/duckdb.sql"


@pytest.mark.parametrize("tampered", [False, True])
def test_production_accepts_published_witness_and_rejects_changed_primitive(
    monkeypatch, tmp_path, tampered
):
    original_raw = producer.raw

    def published_raw(root, source, path):
        assert source != producer.PRIMITIVES, "Production cannot require a local-only ancestor"
        body = original_raw(root, source, path)
        if tampered and source == producer.PRIMITIVE_WITNESS and path == PRIMITIVE:
            return body + b"\n"
        return body

    monkeypatch.setattr(producer, "raw", published_raw)
    out = tmp_path / "artifact"
    if tampered:
        with pytest.raises(ValueError, match="differs from qualified primitive bytes"):
            producer.prepare(ROOT, "HEAD", out, "production")
        assert not (out / "vpacc/_artifact.json").exists()
    else:
        producer.prepare(ROOT, "HEAD", out, "production")
        provenance = json.loads((out / "vpacc/source-provenance.json").read_bytes())
        assert provenance["production"] is True
        assert provenance["privateFixture"] is False
        assert provenance["primitiveWitnessCommit"] == producer.PRIMITIVE_WITNESS
        assert len(provenance["primitiveMembers"]) == 6
        assert {r["sourceCommit"] for r in provenance["primitiveMembers"]} == {producer.PRIMITIVES}
