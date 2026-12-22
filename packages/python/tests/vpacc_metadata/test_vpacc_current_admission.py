"""Current-base metadata composition and historical custody, without a rule evaluator."""

import hashlib
import json
from pathlib import Path
import tarfile

from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[4]


def test_complete_original_author_freeze_is_preserved_as_historical_bytes():
    base = ROOT / "docs/evidence/vpacc-current-admission"
    custody = json.loads((base / "baseline-custody.json").read_text())
    path = base / custody["archive"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == custody["archiveSha256"]
    with tarfile.open(path, "r:gz") as archive:
        entries = archive.getmembers()
        assert all(
            member.isfile()
            and not Path(member.name).is_absolute()
            and ".." not in Path(member.name).parts
            for member in entries
        )
        files = {}
        for member in entries:
            stream = archive.extractfile(member)
            assert stream is not None
            files[member.name] = stream.read()
    name = "docs/evidence/c5-metadata-admission/manifest.json"
    assert hashlib.sha256(files[name]).hexdigest() == custody["baselineManifestSha256"]
    manifest = json.loads(files[name])
    checked = set()
    for part in manifest["parts"]:
        assert hashlib.sha256(files[part["path"]]).hexdigest() == part["sha256"]
        for item in json.loads(files[part["path"]])["files"]:
            assert item["path"] not in checked
            checked.add(item["path"])
            assert hashlib.sha256(files[item["path"]]).hexdigest() == item["sha256"]
    assert len(checked) == 678


def test_apar_and_vpacc_keep_disjoint_metadata_namespaces():
    schema = validator("rule-card.schema.json", ROOT)
    apar = json.loads((ROOT / "rules/apar/r01/card.yaml").read_text())
    vpacc = json.loads((ROOT / "rules/vpacc/airflow/card.yaml").read_text())
    assert schema.is_valid(apar) and schema.is_valid(vpacc)
    apar["math"]["symbols"][0]["vpaccOperand"] = "S"
    assert not schema.is_valid(apar)
    vpacc["math"]["symbols"][0]["aparOperand"] = "S"
    assert not schema.is_valid(vpacc)


def test_combined_catalog_keeps_vpacc_and_apar_capabilities_explicit():
    cards = [json.loads(path.read_text()) for path in (ROOT / "rules").glob("*/*/card.yaml")]
    apar = [card for card in cards if "apar" in card["pipeline"]]
    vpacc = [card for card in cards if "vpacc" in card["pipeline"]]
    assert len(apar) == 28 and len(vpacc) == 3
    apar_ids = {f"apar.r{number:02}" for number in range(1, 29)}
    assert {card["id"] for card in apar} == apar_ids
    for card in [*vpacc, *apar]:
        assert card["status"] == "draft"
        for language, item in card["implementations"].items():
            if language in {"python", "rust", "r", "sql"}:
                assert item["status"] == "implemented"
                assert (ROOT / item["path"]).is_file()
                if language == "r":
                    entrypoint = "apar-api.R" if card["id"] in apar_ids else "vpacc-api.R"
                    assert item["path"] == f"packages/r/R/{entrypoint}"
                if language == "sql":
                    family, name = card["id"].split(".", 1)
                    assert item["path"] == f"packages/sql/{family}/rules/{name}.sql"
            elif language == "axon" and card["id"] in apar_ids:
                assert item["status"] == "implemented"
                assert item["path"] == "packages/axon/native/apar/api.axon"
                assert (ROOT / item["path"]).is_file()
            else:
                assert item["status"] == "not_implemented" and item["path"] is None
    compatibility = json.loads((ROOT / "spec/compatibility.json").read_text())
    assert compatibility["current"] == (ROOT / "spec/VERSION").read_text().strip() == "0.7.0"
    assert compatibility["sourceProfileVersions"]["openfdd-postgres-16b34032-v1"] == "0.3.0"
    assert compatibility["vpaccPolicyVersions"]["oba-vpacc-6964-corrected-60s-v1"] == "0.4.0"


def test_malformed_card_pipeline_reports_schema_error_before_family_lookup(tmp_path):
    from scripts.validate_cards import validate

    (tmp_path / "spec").symlink_to(ROOT / "spec", target_is_directory=True)
    folder = tmp_path / "rules/test/invalid"
    folder.mkdir(parents=True)
    card = json.loads((ROOT / "rules/g36.mzvav/fc01/card.yaml").read_text())
    card["pipeline"] = None
    (folder / "card.yaml").write_text(json.dumps(card))
    _, errors = validate(tmp_path)
    assert errors and any("pipeline" in error for error in errors)


def test_agent_policy_links_are_conditional_on_actual_family_assets(tmp_path):
    import shutil
    from scripts.agent_assets import build_agent_assets

    for folder in ("spec/apar", "conformance", "web"):
        (tmp_path / folder).mkdir(parents=True)
    (tmp_path / "spec/apar/README.md").write_text("APAR fixture policy")
    for name in ("conformance/results.schema.json", "web/catalog.schema.json"):
        shutil.copyfile(ROOT / name, tmp_path / name)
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
    absent = build_agent_assets(tmp_path, catalog, site)
    index = json.loads(absent["spec/index.json"])
    assert index["aparPolicyContract"] == "./apar/README.md"
    assert index["vpaccPolicyContract"] is None
    (tmp_path / "spec/vpacc").mkdir()
    (tmp_path / "spec/vpacc/README.md").write_text("VPACC fixture policy")
    present = build_agent_assets(tmp_path, catalog, site)
    assert json.loads(present["spec/index.json"])["vpaccPolicyContract"] == "./vpacc/README.md"
    assert present["spec/vpacc/README.md"] == b"VPACC fixture policy"
