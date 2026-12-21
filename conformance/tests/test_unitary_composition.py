"""Protect previously admitted metadata while composing the unavailable unitary family."""

import copy
import hashlib
import json
from pathlib import Path
import tarfile

import pytest

from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return json.loads((ROOT / name).read_text())


@pytest.mark.parametrize("family", ["apar/r01", "vpacc/airflow", "g36.szvav/fc06"])
@pytest.mark.parametrize("foreign", ["aparOperand", "vpaccOperand", "unitaryOperand"])
def test_math_labels_are_owned_by_one_metadata_family(family, foreign):
    card = read(f"rules/{family}/card.yaml")
    own = {"apar": "aparOperand", "vpacc": "vpaccOperand", "g36.szvav": "unitaryOperand"}[
        card["family"]
    ]
    if foreign == own:
        assert validator("rule-card.schema.json", ROOT).is_valid(card)
        return
    value = copy.deepcopy(card)
    value["math"]["symbols"][0][foreign] = "otherFamilyLocal"
    assert not validator("rule-card.schema.json", ROOT).is_valid(value)


def test_exact_author_checkpoint_remains_available_after_current_composition():
    directory = ROOT / "docs/evidence/unitary-current-admission"
    receipt = json.loads((directory / "baseline-custody.json").read_text())
    body = (directory / receipt["archive"]).read_bytes()
    assert hashlib.sha256(body).hexdigest() == receipt["archiveSha256"]
    with tarfile.open(directory / receipt["archive"], "r:gz") as archive:

        def get(name):
            member = archive.extractfile(name)
            assert member is not None
            return member.read()

        master = json.loads(get("docs/evidence/unitary-metadata/manifest.json"))
        count = 0
        for part in master["parts"]:
            raw = get(part["path"])
            assert hashlib.sha256(raw).hexdigest() == part["sha256"]
            for item in json.loads(raw)["files"]:
                assert hashlib.sha256(get(item["path"])).hexdigest() == item["sha256"]
                count += 1
        assert count == receipt["files"] == 2282


def test_machine_policy_link_requires_the_family_document(tmp_path):
    from scripts.agent_assets import build_agent_assets

    for name in ("conformance/results.schema.json", "web/catalog.schema.json"):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    catalog = {
        "schemaVersion": "1.1.0",
        "specVersion": "0.4.0",
        "links": {},
        "provenance": {},
        "languages": [],
        "rules": [],
    }
    site = {
        "title": "Fixture",
        "sourceRepository": "https://example.invalid/repo",
        "canonicalUrl": "https://example.invalid/base/",
    }
    assets = build_agent_assets(tmp_path, catalog, site)
    assert json.loads(assets["spec/index.json"])["unitaryPolicyContract"] is None
    target = tmp_path / "spec/unitary/README.md"
    target.parent.mkdir(parents=True)
    target.write_text("Explicit fixture unitary policy")
    assets = build_agent_assets(tmp_path, catalog, site)
    assert json.loads(assets["spec/index.json"])["unitaryPolicyContract"] == "./unitary/README.md"
    assert assets["spec/unitary/README.md"] == target.read_bytes()
