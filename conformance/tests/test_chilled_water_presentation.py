"""Keep published source cases byte-for-byte and diagrams tied to card figures."""

import hashlib
import json
from pathlib import Path

from scripts.chilled_water_presentation import presentation

ROOT = Path(__file__).resolve().parents[2]


def test_literal_chw_assets_and_figures():
    card_path = ROOT / "rules/openfdd/chw-1/card.yaml"
    public = {}
    data = presentation(card_path, public)
    originals = list(card_path.parent.glob("native-vectors/*/case.json"))
    assert {item["id"] for item in data["examples"]} == {p.parent.name for p in originals}
    assert len(public) == 198
    for item in data["examples"]:
        for file in item["files"]:
            raw = (card_path.parent / "native-vectors" / item["id"] / file["name"]).read_bytes()
            assert public[file["url"].removeprefix("./vectors/")] == raw
            assert hashlib.sha256(raw).hexdigest() == file["sha256"]
    for figure in data["figures"]:
        path = next(
            p["path"]
            for p in json.loads(card_path.read_text())["figures"]
            if p["kind"] == figure["kind"]
        )
        original = json.loads((card_path.parent / path).read_text())
        assert figure["alt"] == original["alt"]
        assert figure["graph"] == {key: original[key] for key in ("nodes", "edges")}
