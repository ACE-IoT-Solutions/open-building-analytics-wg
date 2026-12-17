"""Recut complete registered authority bytes; never import/evaluate native science."""

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.chilled_water.admission import unavailable_bytes  # noqa: E402
from scripts.chilled_water.schema_migration import LANGUAGES, PATHS, PROFILE  # noqa: E402
from scripts.chilled_water.validate import validate  # noqa: E402

EVIDENCE = Path("docs/evidence/chw1-registered-sdk-recut-20261217/_generated")
PRESERVATION = Path("docs/evidence/chw1-spec06-metadata-20261216/_generated/preservation.json")
CARD = "rules/openfdd/chw-1/card.yaml"
MANIFEST = "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json"
REGISTRY = "spec/evaluation-profiles/registry.json"
MUTABLE = [CARD, MANIFEST, REGISTRY]
PYTHON = Path("packages/python/src/open_building_analytics/chilled_water")
RUST = Path("packages/rust/crates/oba-rules/src/chilled_water")


def sha(body):
    return hashlib.sha256(body).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def prepare(root=ROOT):
    root = Path(root)
    current = (root / RUST / "source/_generated/contract.json").read_bytes()
    from scripts.chilled_water.authority_v3 import V2_CONTRACT, V3_CONTRACT
    from scripts.chilled_water.authority_v4 import CONTRACT_SHA as V4_CONTRACT
    from scripts.chilled_water.authority_v6 import CONTRACT_SHA as V6_CONTRACT

    if sha(current) == V6_CONTRACT:
        from scripts.chilled_water.authority_v6 import prepared

        return prepared(root)

    if sha(current) == V4_CONTRACT:
        from scripts.chilled_water.authority_v4 import prepared

        return prepared(root)

    if sha(current) == V3_CONTRACT:
        from scripts.chilled_water.authority_v3 import prepared

        return prepared(root)
    if sha(current) == V2_CONTRACT:
        from scripts.chilled_water.recut import prepared

        return prepared(root)
    if sha(current) != "cc8382881f8f270c70946750e8664050e45a3321518cf370a1b59003586807f3":
        raise ValueError("Unknown CHW registered authority contract")
    availability = validate(root)["availability"]
    baseline = unavailable_bytes(root)
    old = root / EVIDENCE / "prototype-v3/python"
    old_contract = json.loads((old / "contract.json").read_bytes())
    assert (
        sha((old / "contract.json").read_bytes())
        == "700664ffcc82407a13a38c39277fa87e98f5f968f46c470518d6902d1ccdbecb"
    )
    old_index = json.loads((old / "authority-index.json").read_bytes())
    assert sha((old / "authority-index.json").read_bytes()) == old_contract["authorityIndexSha256"]
    resources = {}

    def source(name):
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts or name in MUTABLE:
            raise ValueError("Unsafe or mutable immutable-authority path")
        resources[name] = (root / relative).read_bytes()

    for item in old_index["files"]:
        name = item["path"]
        body = (root / name).read_bytes()
        if (
            not name.startswith(("spec/chw-low-delta/v1/", "rules/openfdd/chw-1/"))
            and name != "spec/VERSION"
        ):
            assert sha(body) == item["sha256"], name
        source(name)
    source(PRESERVATION.as_posix())
    for item in json.loads((root / PRESERVATION).read_bytes())["files"]:
        assert sha((root / item["path"]).read_bytes()) == item["sha256"]
        source(item["path"])
    for name in [
        "spec/VERSION",
        "spec/compatibility.json",
        "spec/rule-card.schema.json",
        "spec/roles/oba-roles.json",
    ]:
        source(name)
    for directory in ["spec/chw-low-delta/v1", "rules/openfdd/chw-1"]:
        for path in (root / directory).rglob("*"):
            if path.is_file() and path.relative_to(root).as_posix() not in MUTABLE:
                source(path.relative_to(root).as_posix())
    # Pin importable/compiled adapters too. gate's contract SHA is a self-reference.
    for directory, suffix in [(PYTHON, ".py"), (RUST, ".rs")]:
        for path in (root / directory).glob("*" + suffix):
            if path.stem not in {"gate", "tests"}:
                source(path.relative_to(root).as_posix())
    authority = {
        "formatVersion": 1,
        "profileId": PROFILE,
        "files": [{"path": name, "sha256": sha(body)} for name, body in sorted(resources.items())],
    }
    authority_bytes = encoded(authority)
    manifest = json.loads(baseline[MANIFEST])
    manifest["availability"] = "qualified"
    manifest_bytes = encoded(manifest)
    reference = {"path": MANIFEST, "sha256": sha(manifest_bytes)}
    card = json.loads(baseline[CARD])
    for language in LANGUAGES:
        cap = card["implementations"][language]["profiles"][PROFILE]
        cap["membershipManifest"] = reference
        if language in PATHS:
            cap.update(status="implemented", path=PATHS[language])
    registry = json.loads(baseline[REGISTRY])
    registry["profiles"][PROFILE] = reference
    qualified = {CARD: encoded(card), MANIFEST: manifest_bytes, REGISTRY: encoded(registry)}
    contract = deepcopy(old_contract)
    contract.update(
        {
            "authorityContractVersion": "oba-chw1-registered-authority-v1",
            "metadataVersion": "0.6.0",
            "qualifiedCardSha256": sha(qualified[CARD]),
            "qualifiedManifestSha256": sha(qualified[MANIFEST]),
            "authorityIndexSha256": sha(authority_bytes),
            "mutableQualificationFiles": MUTABLE,
            "unavailableCardSha256": sha(baseline[CARD]),
            "unavailableManifestSha256": sha(baseline[MANIFEST]),
        }
    )
    contract_bytes = encoded(contract)
    ledger = {
        "prototypeContractSha256": sha((old / "contract.json").read_bytes()),
        "registeredContractSha256": sha(contract_bytes),
        "immutableAuthorityFiles": len(resources),
        "expectedCaseIdsUnchanged": contract["caseIds"] == old_contract["caseIds"],
        "allLiveCapabilitiesNIM": availability == "metadata_only",
        "liveProfileAvailability": availability,
        "noEvaluatorExecution": True,
        "hypotheticalQualifiedMetadataOnly": [
            {
                "path": name,
                "beforeSha256": sha(baseline[name]),
                "afterSha256": sha(body),
            }
            for name, body in qualified.items()
        ],
        "immutableChangesFromPrototype": [
            {
                "path": item["path"],
                "beforeSha256": item["sha256"],
                "afterSha256": sha(resources[item["path"]]),
            }
            for item in old_index["files"]
            if item["sha256"] != sha(resources[item["path"]])
        ],
    }
    return resources, contract_bytes, authority_bytes, qualified, ledger


def write_snapshots(root=ROOT):
    root = Path(root)
    if sha((root / RUST / "source/_generated/contract.json").read_bytes()) != (
        "cc8382881f8f270c70946750e8664050e45a3321518cf370a1b59003586807f3"
    ):
        raise ValueError("Historical snapshot writer cannot overwrite a registered authority")
    if validate(root)["availability"] != "metadata_only":
        raise ValueError("Preserve the original pre-admission snapshot and recut ledger")
    resources, contract, authority, qualified, ledger = prepare(root)
    for directory in [PYTHON, RUST]:
        target = root / directory / "source/_generated"
        (target / "contract.json").write_bytes(contract)
        (target / "authority-index.json").write_bytes(authority)
    output = root / EVIDENCE
    output.mkdir(exist_ok=True)
    for name, body in qualified.items():
        target = output / "qualified-postimages" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    (output / "recut-ledger.json").write_bytes(encoded(ledger))
    print(
        json.dumps(
            {
                "contractSha256": sha(contract),
                "authoritySha256": sha(authority),
                "immutableFiles": len(resources),
            }
        )
    )


def fixture(output, root=ROOT):
    """Ordinary development metadata only; never an installed-artifact proof."""
    output = Path(output)
    if output.exists():
        raise ValueError("Preserve prior physical fixture")
    resources, contract, authority, qualified, ledger = prepare(root)
    for name, body in {**resources, **qualified}.items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    # The fixture is assembled from current snapshots, not an alternative contract.
    for directory in [PYTHON, RUST]:
        target = root / directory / "source/_generated"
        if (target / "contract.json").read_bytes() != contract or (
            target / "authority-index.json"
        ).read_bytes() != authority:
            raise ValueError("Registered native snapshots differ from fixture recipe")
    return ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fixture-root", type=Path)
    group.add_argument("--prototype-root", type=Path)
    args = parser.parse_args()
    if args.prototype_root is not None:
        from scripts.chilled_water.historical_fixture import restore

        restore(args.prototype_root, ROOT)
    elif args.fixture_root is None:
        write_snapshots()
    else:
        fixture(args.fixture_root)
