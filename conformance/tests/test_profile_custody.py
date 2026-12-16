"""New capability declarations cannot change old rule meaning or frozen evidence."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from scripts.unitary_profile_custody import PREIMAGES, preserves_global_card, profile_card_bytes

ROOT = Path(__file__).resolve().parents[2]
PINS = (
    ROOT
    / "docs/evidence/openfdd-schedule-runtime-metadata-20261215/_generated/protected-preimages.json"
)


def test_all_profile_additions_preserve_frozen_global_cards():
    pins = json.loads(PINS.read_bytes())
    for condition in range(2, 16):
        name = f"rules/g36.szvav/fc{condition:02}/card.yaml"
        assert preserves_global_card(ROOT, name, pins[name]), name


@pytest.mark.parametrize("mutation", ["condition", "extra_profile_field", "preimage"])
def test_metadata_projection_rejects_unreviewed_changes(tmp_path, mutation):
    name = "rules/g36.szvav/fc02/card.yaml"
    for relative in (Path(name), PREIMAGES / name):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    path = tmp_path / name
    document = deepcopy(json.loads(path.read_bytes()))
    if mutation == "condition":
        document["pipeline"]["unitary"]["condition"] = 3
    elif mutation == "extra_profile_field":
        document["implementations"]["python"]["profiles"]["oba-unitary-szvav-json-v1"]["extra"] = (
            True
        )
    else:
        original = tmp_path / PREIMAGES / name
        original.write_bytes(original.read_bytes() + b" ")
    path.write_bytes(profile_card_bytes(document))
    expected = json.loads(PINS.read_bytes())[name]
    assert not preserves_global_card(tmp_path, name, expected)
