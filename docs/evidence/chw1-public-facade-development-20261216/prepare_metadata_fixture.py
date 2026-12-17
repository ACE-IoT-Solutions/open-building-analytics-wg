"""Materialize ordinary owned metadata resources; no native evaluation or live metadata edit."""

from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = Path("/tmp/oba-chw1-public-facade-development-20261216/positive-metadata-v3")
PROFILE = "openfdd-chw-low-dt-postgres-16b34032-v1"
RULE = "openfdd.chw-1"
MANIFEST = "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json"
PUBLIC = ROOT / "docs/evidence/chw1-public-contract-proposal-20261216"
LANGUAGES = ("python", "rust", "sql", "r", "axon", "cdl")
PATHS = {
    "python": "packages/python/src/open_building_analytics/chilled_water/__init__.py",
    "rust": "packages/rust/crates/oba-rules/src/chilled_water/mod.rs",
}


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def main(output, emit_native=False):
    assert not output.exists(), "Preserve previous physical fixture before new preparation"
    resources = {}

    def add(path, data):
        assert path not in resources or resources[path] == data
        resources[path] = data

    def source(path):
        add(path, (ROOT / path).read_bytes())

    for prefix in [
        "docs/evidence/chw1-source-hand-authority-20261216",
        "docs/evidence/chw1-original-postgresql-probe-20261216",
        "docs/evidence/chw1-time-scale-postgresql-probe-20261216",
        "docs/evidence/chw1-public-contract-proposal-20261216",
        "docs/evidence/oa1-pg-text-type-witness-20261216",
    ]:
        for path in (ROOT / prefix).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                source(path.relative_to(ROOT).as_posix())
    for name in [
        "docs/evidence/oa1-hand-authority-20261216/_generated/source-pins.json",
        "docs/evidence/chw1-source-hand-authority-20261216/_generated/source-pins.json",
    ]:
        source(name)
        packet = json.loads((ROOT / name).read_bytes())
        for item in packet.get("files", packet.get("supplement", [])):
            data = (ROOT / item["path"]).read_bytes()
            assert hashlib.sha256(data).hexdigest() == item["sha256"]
            add(item["path"], data)
    for prefix in [
        "packages/python/src/open_building_analytics/_chw1_candidate",
        "packages/python/src/open_building_analytics/openfdd_profile/_codec",
        "packages/rust/crates/oba-rules/src/chw1_candidate",
        "packages/rust/crates/oba-rules/src/openfdd_profile",
    ]:
        for path in (ROOT / prefix).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                source(path.relative_to(ROOT).as_posix())
    for record in json.loads(
        (
            ROOT
            / "docs/evidence/chw1-private-native-20261216/_generated/source-fixtures-index.json"
        ).read_bytes()
    )["records"]:
        for name in record["files"]:
            source(
                "docs/evidence/chw1-private-native-20261216/_generated/source-observations/"
                + record["id"]
                + "/"
                + name
            )
    source("docs/evidence/chw1-private-native-20261216/_generated/source-fixtures-index.json")
    for name in ["ROLE-AMENDMENT.md", "roles-amended.json", "role-kind-audit.json"]:
        source((HERE / name).relative_to(ROOT).as_posix())
    source("spec/roles/upstream/openfdd-roles.json")
    for path in (PUBLIC / "schema-draft").glob("*.json"):
        add("spec/chw-low-delta/v1/" + path.name, path.read_bytes())
    add("spec/VERSION", b"0.6.0\n")
    add(
        "rules/openfdd/chw-1/notes.md",
        (
            ROOT / "docs/evidence/chw1-source-hand-authority-20261216/card-draft/notes.md"
        ).read_bytes(),
    )
    add(
        "rules/openfdd/chw-1/figures/source-flow.json",
        (
            ROOT / "docs/evidence/chw1-source-hand-authority-20261216/card-draft/source-flow.json"
        ).read_bytes(),
    )
    projected = json.loads((PUBLIC / "_generated/projected-source-index.json").read_bytes())
    for item in projected["records"]:
        relative = "rules/openfdd/chw-1/native-vectors/" + item["caseId"] + "/case.json"
        add(
            relative,
            encoded(
                {
                    "id": item["caseId"],
                    "ruleId": RULE,
                    "kind": item["kind"],
                    "comparison": "complete-public-envelope",
                    "basis": {
                        "kind": "pinned-original-source-projection",
                        "sourceObservationSha256": item["originalSourceActualSha256"],
                    },
                    "requestRef": {
                        "path": "docs/evidence/chw1-public-contract-proposal-20261216/_generated/projected-source-corpus/"
                        + item["caseId"]
                        + "/request.json",
                        "sha256": item["requestSha256"],
                    },
                    "expectedRef": {
                        "path": "docs/evidence/chw1-public-contract-proposal-20261216/_generated/projected-source-corpus/"
                        + item["caseId"]
                        + "/expected.json",
                        "sha256": item["expectedSha256"],
                    },
                }
            ),
        )
    authority = {
        "formatVersion": 1,
        "profileId": PROFILE,
        "files": [
            {"path": path, "sha256": hashlib.sha256(data).hexdigest()}
            for path, data in sorted(resources.items())
        ],
    }
    authority_bytes = encoded(authority)
    index = json.loads((PUBLIC / "_generated/projected-source-index.json").read_bytes())
    cases = [
        {
            "ruleId": RULE,
            "caseId": r["caseId"],
            "kind": r["kind"],
            "case": {
                "path": "rules/openfdd/chw-1/native-vectors/" + r["caseId"] + "/case.json",
                "sha256": hashlib.sha256(
                    resources["rules/openfdd/chw-1/native-vectors/" + r["caseId"] + "/case.json"]
                ).hexdigest(),
            },
            "request": {
                "path": "docs/evidence/chw1-public-contract-proposal-20261216/_generated/projected-source-corpus/"
                + r["caseId"]
                + "/request.json",
                "sha256": r["requestSha256"],
            },
            "expected": {
                "path": "docs/evidence/chw1-public-contract-proposal-20261216/_generated/projected-source-corpus/"
                + r["caseId"]
                + "/expected.json",
                "sha256": r["expectedSha256"],
            },
        }
        for r in index["records"]
    ]
    manifest = {
        "schemaVersion": "oba-profile-membership-v2",
        "profileId": PROFILE,
        "transportId": "oba-openfdd-chw-low-dt-json-v1",
        "authorityId": "oba-openfdd-chw-low-dt-hand-source-20261216",
        "outputContractId": "oba-openfdd-chw-low-dt-aggregate-v1",
        "conformanceLevel": 1,
        "family": "openfdd",
        "availability": "qualified",
        "sourcePreservation": {
            "path": "docs/evidence/chw1-public-contract-proposal-20261216/_generated/freeze.json",
            "sha256": hashlib.sha256(
                resources[
                    "docs/evidence/chw1-public-contract-proposal-20261216/_generated/freeze.json"
                ]
            ).hexdigest(),
        },
        "cases": cases,
    }
    manifest_bytes = encoded(manifest)
    reference = {"path": MANIFEST, "sha256": hashlib.sha256(manifest_bytes).hexdigest()}
    implementations = {}
    for language in LANGUAGES:
        implementations[language] = {
            "status": "not_implemented",
            "path": None,
            "profiles": {
                PROFILE: {
                    "schemaVersion": "oba-profile-capability-v2",
                    "profileId": PROFILE,
                    "outputContractId": manifest["outputContractId"],
                    "conformanceLevel": 1,
                    "status": "implemented" if language in PATHS else "not_implemented",
                    "path": PATHS.get(language),
                    "authorityId": manifest["authorityId"],
                    "membershipManifest": reference,
                }
            },
        }
    proposed = json.loads((PUBLIC / "card-and-registry-proposed.json").read_bytes())
    card = {
        "id": RULE,
        "family": "openfdd",
        "title": "Low chilled-water temperature rise",
        "status": "draft",
        "specVersion": "0.6.0",
        "equipmentKinds": proposed["equipmentKinds"],
        "pipeline": proposed["pipeline"],
        "outputs": {"contractId": manifest["outputContractId"], "conformanceLevel": 1},
        "implementations": implementations,
    }
    card_bytes = encoded(card)
    registry = json.loads((HERE / "registry-seed.json").read_bytes())
    assert PROFILE not in registry["profiles"]
    registry["profiles"][PROFILE] = reference
    for path, data in {
        "rules/openfdd/chw-1/card.yaml": card_bytes,
        MANIFEST: manifest_bytes,
        "spec/evaluation-profiles/registry.json": encoded(registry),
    }.items():
        add(path, data)
    contract = {
        "profileId": PROFILE,
        "ruleId": RULE,
        "cardPath": "rules/openfdd/chw-1/card.yaml",
        "qualifiedCardSha256": hashlib.sha256(card_bytes).hexdigest(),
        "manifestPath": MANIFEST,
        "qualifiedManifestSha256": reference["sha256"],
        "authorityIndexSha256": hashlib.sha256(authority_bytes).hexdigest(),
        "authorityId": manifest["authorityId"],
        "outputContractId": manifest["outputContractId"],
        "implementationPaths": PATHS,
        "conformanceLevel": 1,
        "caseIds": [r["caseId"] for r in cases],
        "canonicalRoleMappingRef": {
            "path": (HERE / "roles-amended.json").relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256((HERE / "roles-amended.json").read_bytes()).hexdigest(),
        },
    }
    for prefix in [
        "packages/python/src/open_building_analytics/chilled_water/source/_generated",
        "packages/rust/crates/oba-rules/src/chilled_water/source/_generated",
    ]:
        target = ROOT / prefix
        if emit_native:
            target.mkdir(parents=True, exist_ok=True)
            (target / "contract.json").write_bytes(encoded(contract))
            (target / "authority-index.json").write_bytes(authority_bytes)
        else:
            assert (target / "contract.json").read_bytes() == encoded(contract), (
                "Compiled contract does not match fixture recipe"
            )
            assert (target / "authority-index.json").read_bytes() == authority_bytes, (
                "Compiled authority does not match fixture recipe"
            )
    for path, data in resources.items():
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    ledger = {
        "scope": "Ordinary isolated development METADATA fixture, not registered/installed/qualified production artifact",
        "root": str(output),
        "contractSha256": hashlib.sha256(encoded(contract)).hexdigest(),
        "authorityFiles": len(authority["files"]),
        "resourceFiles": len(resources),
        "mutableMetadataFiles": [
            "rules/openfdd/chw-1/card.yaml",
            MANIFEST,
            "spec/evaluation-profiles/registry.json",
        ],
        "threePostimages": {
            path: hashlib.sha256(resources[path]).hexdigest()
            for path in [
                "rules/openfdd/chw-1/card.yaml",
                MANIFEST,
                "spec/evaluation-profiles/registry.json",
            ]
        },
        "liveMetadataChanged": False,
        "nativeExecuted": False,
    }
    if emit_native:
        (HERE / "fixture-ledger.json").write_bytes(encoded(ledger))
    print(json.dumps(ledger, indent=2))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--emit-native-snapshots", action="store_true")
    options = parser.parse_args()
    main(options.output, options.emit_native_snapshots)
