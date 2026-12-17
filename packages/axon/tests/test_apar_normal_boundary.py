"""Normal dispatcher metadata preaccess checks; no native or scientific execution."""

import json
from pathlib import Path
import shutil

import pytest

from packages.axon.harness.apar_api import APARError
from packages.axon.runner import collect
from scripts.apar_axon_custody import PATH, PLAN

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize("variant", ["alias", "wrong-path", "changed-science"])
def test_apar_metadata_refuses_before_invalid_vector_payload(tmp_path, variant):
    relative = "rules/apar/r01/card.yaml"
    card = json.loads((ROOT / PLAN / "proposed-production-postimages" / relative).read_bytes())
    if variant == "alias":
        card["id"] = "apar.r1"
        card["family"] = "foreign"
    elif variant == "wrong-path":
        card["implementations"]["axon"]["path"] = "foreign.axon"
    else:
        card["parameters"][0]["default"] = 999
    path = tmp_path / relative
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(card))
    native = tmp_path / PATH
    native.parent.mkdir(parents=True)
    shutil.copy2(ROOT / PATH, native)
    payload = path.parent / "vectors/never-open/case.json"
    payload.parent.mkdir(parents=True)
    payload.write_text("INVALID JSON MUST NOT BE READ")
    with pytest.raises(APARError) as caught:
        collect(tmp_path, "*")
    assert caught.value.code == (
        "invalid_configuration" if variant == "changed-science" else "not_implemented"
    )
