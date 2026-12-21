"""Catalog publication tests use metadata-only fixture reports, never native rule oracles."""

import hashlib
import json
from pathlib import Path
import shutil
import sys
import subprocess
from urllib.parse import urljoin, urlparse

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from conformance.provenance import corpus_digest  # noqa: E402 - direct pytest repository bootstrap
from scripts.build_catalog import synchronize  # noqa: E402 - direct pytest repository bootstrap
from scripts import catalog_data  # noqa: E402 - direct pytest repository bootstrap
from scripts.catalog_data import build_catalog  # noqa: E402 - direct pytest repository bootstrap


@pytest.fixture
def catalog_root(tmp_path):
    for name in [
        "web/site.json",
        "web/catalog.schema.json",
        "web/src/data/families.json",
        "spec/VERSION",
        "spec/roles/oba-roles.json",
        "spec/sources.json",
        "conformance/provenance.py",
        "conformance/results.schema.json",
        "spec/ontology/equipment-discovery.json",
        "spec/schemas/equipment-discovery.schema.json",
        "spec/ontologies/brick-1.5.0.ttl",
        "spec/ontologies/lock.json",
        "spec/ontologies/s223-equipment-terms.ttl",
        "spec/ontologies/s223-equipment-lock.json",
        "spec/ontology/equipment-profiles.ttl",
    ]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
    shutil.copytree(ROOT / "spec/ontology", tmp_path / "spec/ontology", dirs_exist_ok=True)
    shutil.copytree(ROOT / "spec/schemas", tmp_path / "spec/schemas", dirs_exist_ok=True)
    for source in (ROOT / "spec").glob("*.schema.json"):
        shutil.copy2(source, tmp_path / "spec" / source.name)
    for name in ["semantics.md", "operating-state.md"]:
        if (ROOT / "spec" / name).exists():
            shutil.copy2(ROOT / "spec" / name, tmp_path / "spec" / name)
    (tmp_path / "rules").mkdir(exist_ok=True)
    shutil.copy2(ROOT / "rules/crosswalk.yaml", tmp_path / "rules/crosswalk.yaml")
    source = ROOT / "rules/g36.mzvav/fc01"
    card = json.loads((source / "card.yaml").read_text())
    for language, impl in card["implementations"].items():
        impl["status"] = "implemented" if language == "python" else "not_implemented"
        if language != "python":
            impl["path"] = None
    folder = tmp_path / "rules/g36.mzvav/fc01"
    from scripts.kb.role_map import read_mapping

    mapping = read_mapping(ROOT)
    names = {role["name"] for roles in card["roles"].values() for role in roles}
    mapping["mappingFiles"] = []
    mapping["mappings"] = [row for row in mapping["mappings"] if row["currentName"] in names]
    # This metadata fixture has no source-family runtime or scientific evidence.
    # Keep its semantic source local instead of copying other real cards into rules/.
    for row in mapping["mappings"]:
        row.pop("sourceBinding", None)
        for field in ("semantic", "representation", "derivation", "configuration", "observation"):
            if field in row:
                row[field]["source"] = "spec/semantics.md"
    (tmp_path / "spec/ontology/role-map.yaml").write_text(json.dumps(mapping))
    vector = folder / "vectors/one"
    vector.mkdir(parents=True)
    (folder / "card.yaml").write_text(json.dumps(card))
    definition = json.loads((source / "vectors/fault/case.json").read_text())
    definition["id"] = "one"
    (vector / "case.json").write_text(json.dumps(definition))
    for filename in ["input.csv", "expected.json"]:
        shutil.copy2(source / "vectors/fault" / filename, vector / filename)
    native = tmp_path / card["implementations"]["python"]["path"]
    native.parent.mkdir(parents=True)
    native.write_text("raise AssertionError('catalog publication must not evaluate kernels')\n")
    # This synthetic report only exercises metadata freshness and is not conformance evidence.
    report = {
        "language": "python",
        "corpusDigest": corpus_digest(tmp_path, "python"),
        "results": [
            {
                "ruleId": card["id"],
                "caseId": "one",
                "level": 2,
                "pass": True,
                "differences": [],
                "implementationVersion": "metadata-fixture",
                "runtimeVersion": "metadata-fixture",
            }
        ],
    }
    reports = tmp_path / "conformance/results"
    reports.mkdir()
    (reports / "python.json").write_text(json.dumps(report))
    return tmp_path


def test_fresh_matrix_drives_availability_and_stale_public_green_cannot_survive(catalog_root):
    first = synchronize(catalog_root)
    assert first["rules"][0]["verifiedLanguages"] == ["python"]
    # Mutate the source after a green public matrix exists. Recompute; do not trust that asset.
    path = catalog_root / "rules/g36.mzvav/fc01/vectors/one/case.json"
    definition = json.loads(path.read_text())
    definition["params"]["pressureError"] = 26
    path.write_text(json.dumps(definition))
    current, _, _ = build_catalog(catalog_root)
    assert current["rules"][0]["verifiedLanguages"] == []
    assert current["rules"][0]["verification"]["python"]["status"] == "stale"
    assert "stale" in current["rules"][0]["verification"]["python"]["reason"]


def test_public_definition_is_exact_canonical_bytes_and_inventory_hashes(catalog_root):
    catalog = synchronize(catalog_root)
    card = catalog_root / "rules/g36.mzvav/fc01/card.yaml"
    public = catalog_root / "web/public/rules/g36.mzvav.fc01.json"
    assert card.read_bytes() == public.read_bytes()
    assert (
        hashlib.sha256(public.read_bytes()).hexdigest() == catalog["rules"][0]["source"]["sha256"]
    )
    jsonschema.validate(catalog, json.loads((catalog_root / "web/catalog.schema.json").read_text()))
    synchronize(catalog_root, check=True)
    inventory = json.loads((catalog_root / "web/public/catalog-assets.json").read_text())
    for entry in inventory["assets"]:
        assert (
            hashlib.sha256((catalog_root / "web/public" / entry["path"]).read_bytes()).hexdigest()
            == entry["sha256"]
        )


def test_existing_upstream_variant_is_discoverable_by_its_authored_fault_idea(catalog_root):
    path = catalog_root / "rules/crosswalk.yaml"
    path.write_text(
        json.dumps(
            [
                {
                    "faultIdea": "Duct pressure below target at full fan command",
                    "cards": [],
                    "externalVariants": [{"id": "g36.mzvav.fc01", "cardAvailable": False}],
                }
            ]
        )
    )
    catalog, _, _ = build_catalog(catalog_root)
    assert catalog["rules"][0]["faultIdeas"] == ["Duct pressure below target at full fan command"]


def test_machine_links_resolve_under_a_nested_site_base(catalog_root):
    catalog = synchronize(catalog_root)
    base = "https://example.test/mounted/rules.json"
    for href in catalog["links"].values():
        assert urljoin(base, href).startswith("https://example.test/mounted/")
    rule = catalog["rules"][0]
    assert (
        urljoin(base, rule["links"]["page"]) == "https://example.test/mounted/#rules/g36.mzvav.fc01"
    )
    vector_url = urljoin(base, rule["links"]["vectors"])
    vector_index = json.loads(
        (catalog_root / "web/public/rule-vectors/g36.mzvav.fc01.json").read_text()
    )
    for href in vector_index["vectors"][0]["links"].values():
        assert urlparse(urljoin(vector_url, href)).path.startswith(
            "/mounted/vectors/g36.mzvav.fc01/one/"
        )


def test_capabilities_distinguish_local_csv_from_remote_evaluation(catalog_root):
    synchronize(catalog_root)
    value = json.loads((catalog_root / "web/public/capabilities.json").read_text())
    assert value["verifiedRuleIdsByLanguage"]["python"] == ["g36.mzvav.fc01"]
    assert value["capabilities"]["remoteEvaluationApi"]["supported"] is False
    assert value["capabilities"]["bringYourOwnCsv"]["supported"] is True
    assert value["capabilities"]["bringYourOwnCsv"]["url"] == "./#playground"
    assert "no remote evaluation API" in value["capabilities"]["bringYourOwnCsv"]["execution"]
    assert "qualified bindings" in value["capabilities"]["columnChecklist"]["scope"].lower()


def test_missing_family_guide_or_role_is_rejected(catalog_root):
    path = catalog_root / "rules/g36.mzvav/fc01/card.yaml"
    card = json.loads(path.read_text())
    card["family"] = "missing.family"
    path.write_text(json.dumps(card))
    with pytest.raises(ValueError, match="family scope"):
        build_catalog(catalog_root)
    card["family"] = "g36.mzvav"
    card["roles"]["required"][0]["name"] = "unregistered_role"
    path.write_text(json.dumps(card))
    with pytest.raises(ValueError, match="role registry"):
        build_catalog(catalog_root)


def test_stale_files_are_reported_and_only_prior_managed_assets_are_removed(catalog_root):
    synchronize(catalog_root)
    public = catalog_root / "web/public"
    (public / "robots.txt").write_text("stale")
    with pytest.raises(ValueError, match="robots.txt"):
        synchronize(catalog_root, check=True)
    (public / "unrelated.txt").write_text("keep")
    shutil.rmtree(catalog_root / "rules/g36.mzvav")
    synchronize(catalog_root)
    assert not (public / "rules/g36.mzvav.fc01.json").exists()
    assert (public / "unrelated.txt").read_text() == "keep"


def test_unrelated_git_commit_keeps_catalog_and_card_provenance_stable(catalog_root):
    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=catalog_root, capture_output=True, text=True, check=True
        ).stdout.strip()

    git("init", "-q")
    git("add", ".")
    git(
        "-c",
        "user.name=Catalog fixture",
        "-c",
        "user.email=catalog@example.invalid",
        "commit",
        "-qm",
        "Initial metadata fixture",
    )
    card_commit = git("rev-parse", "HEAD")
    first = synchronize(catalog_root)
    assert first["rules"][0]["source"]["commit"] == card_commit
    public = catalog_root / "web/public"
    before = {str(p.relative_to(public)): p.read_bytes() for p in public.rglob("*") if p.is_file()}
    (catalog_root / "README.md").write_text("Unrelated documentation change\n")
    git("add", "README.md")
    git(
        "-c",
        "user.name=Catalog fixture",
        "-c",
        "user.email=catalog@example.invalid",
        "commit",
        "-qm",
        "Unrelated documentation",
    )
    assert git("rev-parse", "HEAD") != card_commit
    synchronize(catalog_root, check=True)
    assert before == {
        str(p.relative_to(public)): p.read_bytes() for p in public.rglob("*") if p.is_file()
    }
    card = catalog_root / "rules/g36.mzvav/fc01/card.yaml"
    value = json.loads(card.read_text())
    value["title"] += " local edit"
    card.write_text(json.dumps(value))
    dirty, _, _ = build_catalog(catalog_root)
    source = dirty["rules"][0]["source"]
    assert source["commit"] is None
    assert source["sha256"] == hashlib.sha256(card.read_bytes()).hexdigest()


def test_content_catalog_retains_the_profile_evidence_given_to_matrix_builder(
    catalog_root, monkeypatch
):
    marker = {"scope": "metadata-wiring-fixture-not-science"}
    path = catalog_root / "conformance/profile-results/owned.json"
    path.parent.mkdir()
    path.write_text("{}\n")
    real_builder = catalog_data.build_matrix

    def read_profiles(paths, root):
        assert paths == [path] and root == catalog_root
        return [marker]

    def matrix_with_profiles(reports, root, profile_reports=()):
        assert profile_reports == [marker], "content generation discarded profile evidence"
        matrix = real_builder(reports, root=root)
        matrix["rules"][0]["profiles"] = {"metadata-only-fixture": marker}
        return matrix

    monkeypatch.setattr(catalog_data, "load_profile_reports", read_profiles)
    monkeypatch.setattr(catalog_data, "build_matrix", matrix_with_profiles)
    _, assets, _ = catalog_data.build_catalog(catalog_root)
    emitted = json.loads(assets["conformance.json"])
    assert emitted["rules"][0]["profiles"] == {"metadata-only-fixture": marker}


def test_profile_downloads_are_exact_current_bytes_and_stale_assets_are_removed(
    catalog_root, monkeypatch
):
    from conformance import profiles

    directory = catalog_root / "conformance/profile-results"
    directory.mkdir()
    fresh = directory / "current.json"
    stale = directory / "stale.json"
    fresh.write_bytes(b'{ "scope": "copy-mechanics-only", "decimal": "0.00" }\n')
    stale.write_bytes(b'{"scope":"old-copy-mechanics-only"}\n')
    schema = catalog_root / "conformance/profile-results.schema.json"
    shutil.copy2(ROOT / "conformance/profile-results.schema.json", schema)
    manifest = catalog_root / "spec/evaluation-profiles/_generated/oa1-aggregate-v1.json"
    manifest.parent.mkdir(parents=True)
    shutil.copy2(ROOT / manifest.relative_to(catalog_root), manifest)
    output_schema = catalog_root / "spec/minimum-oa/v1/response.schema.json"
    output_schema.parent.mkdir(parents=True)
    shutil.copy2(ROOT / output_schema.relative_to(catalog_root), output_schema)

    def metadata_only_reader(paths, root):
        assert root == catalog_root
        return [{"_stale": path == stale} for path in paths]

    monkeypatch.setattr(profiles, "load_profile_reports", metadata_only_reader)
    monkeypatch.setattr(catalog_data, "load_profile_reports", metadata_only_reader)
    synchronize(catalog_root)
    public = catalog_root / "web/public"
    target = public / "conformance/profile-results/current.json"
    assert target.read_bytes() == fresh.read_bytes()
    assert not (public / "conformance/profile-results/stale.json").exists()
    assert (public / "schemas/profile-results.schema.json").read_bytes() == schema.read_bytes()
    assert (public / manifest.relative_to(catalog_root)).read_bytes() == manifest.read_bytes()
    assert (
        public / output_schema.relative_to(catalog_root)
    ).read_bytes() == output_schema.read_bytes()
    # Staleness on a later build cannot leave the previous download published.
    fresh.unlink()
    synchronize(catalog_root)
    assert not target.exists()
