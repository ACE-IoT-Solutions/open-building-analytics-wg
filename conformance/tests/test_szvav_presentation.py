"""Readonly projection custody; native expected bytes remain independent inputs."""

import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from conformance.unitary_szvav import BASE, IDS
from scripts.unitary_szvav_presentation import presentation, schema_closure

ROOT = Path(__file__).resolve().parents[2]


def test_all_current_literals_and_recursive_schemas_are_byte_exact():
    assets, identities, legacy_count = {}, set(), 0
    for rule_id in IDS:
        card = ROOT / "rules/g36.szvav" / rule_id.rsplit(".", 1)[1] / "card.yaml"
        projected = presentation(ROOT, card, assets)
        legacy_count += projected["legacyConditionCount"]
        assert projected["profileId"] == "oba-unitary-szvav-json-v1"
        assert projected["authorityId"] == "oba-szvav-native-hand-20261216-v2"
        assert projected["stateScope"] == "derived-only-v1"
        assert projected["examples"]
        for example in projected["examples"]:
            assert example["id"] not in identities
            identities.add(example["id"])
            original = ROOT / BASE / "cases" / example["id"].removeprefix("native:")
            for url, name in [
                (example["url"], "request"),
                (example["expectedUrl"], "expected"),
                (example["authorityUrl"], "authority"),
            ]:
                key = url.removeprefix("./vectors/")
                body = (original / (name + ".json")).read_bytes()
                assert assets[key] == body
                assert example["sha256"][name] == hashlib.sha256(body).hexdigest()
            assert (
                example["requestJson"].encode("utf-8") == (original / "request.json").read_bytes()
            )
        for contract in projected["contracts"]:
            key = contract["url"].removeprefix("./vectors/")
            assert assets[key] == (ROOT / contract["path"]).read_bytes()
        assert json.loads(assets[f"{rule_id}/native/index.json"]) == projected
    manifest = json.loads((ROOT / BASE / "manifest.json").read_bytes())
    assert identities == {"native:" + row["id"] for row in manifest["cases"]}
    assert len(identities) == 253 and legacy_count == 363
    for schema in schema_closure(ROOT):

        def visit(value):
            if isinstance(value, dict):
                ref = value.get("$ref")
                if ref and urlsplit(ref).path:
                    target = (schema.parent / urlsplit(ref).path).resolve()
                    key = "_szvav-contracts/" + target.relative_to(ROOT.resolve()).as_posix()
                    assert key in assets
                for child in value.values():
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        visit(json.loads(schema.read_bytes()))


@pytest.mark.parametrize(
    "reference", ["https://example.invalid/schema.json", "../../../../escape.json"]
)
def test_schema_projection_refuses_remote_and_escaping_references(tmp_path, reference):
    schema = tmp_path / "spec/unitary-native/szvav-v1/request.schema.json"
    schema.parent.mkdir(parents=True)
    schema.write_text(json.dumps({"$ref": reference}))
    with pytest.raises(ValueError):
        schema_closure(tmp_path)
