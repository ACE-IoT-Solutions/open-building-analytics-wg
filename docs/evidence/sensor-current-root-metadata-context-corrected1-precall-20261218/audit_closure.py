"""Read-only Git metadata closure audit; never imports a producer or evaluator."""

import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "sensor-current-root-runtime-qualification-precall-20261218"
sys.path.insert(0, str(OLD))


def main():
    from inventory import Git

    git = Git()
    old = json.loads((OLD / "_generated/source-files.json").read_bytes())
    required = set()
    references = []
    parsed = set()

    def read(name):
        required.add(name)
        return git.read(name)[1]

    def doc(name):
        parsed.add(name)
        return json.loads(read(name))

    def leaves(value, origin):
        if isinstance(value, list):
            for item in value:
                leaves(item, origin)
        elif isinstance(value, dict):
            for key, item in value.items():
                if key in git.entries:
                    read(key)
                    references.append({"origin": origin, "path": key, "declared": item})
                if key == "path" and isinstance(item, str) and item in git.entries:
                    read(item)
                    references.append(
                        {"origin": origin, "path": item, "declared": value.get("sha256")}
                    )
                leaves(item, origin)
        elif isinstance(value, str) and value in git.entries:
            read(value)

    registry = doc("spec/evaluation-profiles/registry.json")
    manifests = {}
    for profile, ref in registry["profiles"].items():
        manifest = doc(ref["path"])
        manifests[profile] = manifest
        leaves(manifest, ref["path"])
        for key in ["sourcePreservation", "preservationInventory"]:
            if key in manifest:
                path = manifest[key]["path"]
                leaves(doc(path), path)
        for case in manifest["cases"]:
            for field in ["case", "request", "expected"]:
                if field in case:
                    path = case[field]["path"]
                    leaves(doc(path), path)
    for module, count in [("minimum_oa", 1251), ("chilled_water", 933), ("condenser_water", 179)]:
        base = f"packages/rust/crates/oba-rules/src/{module}/source/_generated/"
        contract = doc(base + "contract.json")
        index = doc(base + "authority-index.json")
        assert len(index["files"]) == count
        leaves(contract, base + "contract.json")
        leaves(index, base + "authority-index.json")
    current_path = "docs/evidence/szvav-native-hand-authority-20261216/CURRENT.json"
    current = doc(current_path)
    leaves(doc(current["freezePath"]), current["freezePath"])
    for path in [
        "docs/unitary-native/_generated/szvav-hand-v2/source-pins.json",
        "docs/unitary-native/_generated/szvav-hand-v2/manifest.json",
        "docs/evidence/oa1-hand-authority-20261216/_generated/hand-freeze.json",
        "docs/evidence/oa1-hand-authority-20261216/_generated/source-pins.json",
    ]:
        leaves(doc(path), path)
    # Actual metadata implementation files: inventory exact literal file paths.
    # Directory strings are not file reads; broad expansion would add passive logs.
    modules = [
        name
        for name in git.entries
        if name.endswith(".py")
        and (
            name.startswith(
                ("scripts/minimum_oa/", "scripts/chilled_water/", "scripts/cw_primary/")
            )
            or name
            in {
                "conformance/profiles.py",
                "conformance/minimum_oa.py",
                "conformance/chilled_water.py",
                "conformance/condenser_water.py",
                "conformance/condenser_water_protocol.py",
                "conformance/unitary_szvav.py",
            }
        )
    ]
    for name in modules:
        raw = read(name)
        for node in ast.walk(ast.parse(raw)):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                ref = node.value
                if ref in git.entries:
                    read(ref)
    passive = {
        "packages/rust/crates/oba-rules/build.rs": "recut_write source mutation tool; not called by metadata membership/digest",
        "docs/evidence/chw1-public-facade-development-20261216/_generated/first-source-development-proof.tar.gz": "historical_fixture.restore archive; not called by current metadata membership/digest",
    }
    required.difference_update(passive)
    additions = {}
    for name in sorted(required - set(old)):
        resolved, raw = git.read(name)
        additions[name] = {
            **git.entries[name],
            "resolvedGitPath": resolved,
            "mode": int(git.entries[resolved]["gitMode"][-3:], 8),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    parent = json.loads(
        Path(
            "/tmp/oba-current-root-preflight-preservation-source-review-20261218/missing-preservation-pins.json"
        ).read_bytes()
    )
    (HERE / "_generated/additions-observed.json").write_text(json.dumps(additions, indent=2) + "\n")
    role_witness = "docs/evidence/aircx-sql-root-integration-20261218/_generated/cw-role-custody/before.json.gz"
    assert {
        name: row["sha256"] for name, row in additions.items() if name != role_witness
    } == parent
    assert len(additions) == 17
    assert sum(row["bytes"] for name, row in additions.items() if name != role_witness) == 52650
    # Build hook consumes Python project files, cards, three authority indices,
    # mutableQualificationFiles and sourceToolingRefs: enumerate these exact sets.
    build = {
        name
        for name in old
        if name.startswith("packages/python/")
        or name.endswith("card.yaml")
        and name.startswith("rules/")
    }
    build.add("LICENSE")
    for module in ["minimum_oa", "chilled_water", "condenser_water"]:
        base = f"packages/python/src/open_building_analytics/{module}/source/_generated/"
        contract = doc(base + "contract.json")
        build.update(row["path"] for row in doc(base + "authority-index.json")["files"])
        build.update(contract["mutableQualificationFiles"])
        build.update(row["path"] for row in contract.get("currentSourceToolingRefs", []))
    assert not set(additions) & build
    generated = HERE / "_generated"
    generated.mkdir(exist_ok=True)
    for filename, value in {
        "additions.json": additions,
        "metadata-read-closure.json": {
            "requiredPaths": sorted(required),
            "parsedJsonInventories": sorted(parsed),
            "references": references,
        },
        "build-input-paths.json": sorted(build),
        "closure-receipt.json": {
            "sourceHead": git.head,
            "additions": len(additions),
            "additionBytes": sum(row["bytes"] for row in additions.values()),
            "passiveToolLiteralsExcluded": passive,
            "allFourProfilesAudited": True,
            "buildInputIntersection": [],
            "sourceOnly": True,
            "metadataModules": modules,
        },
    }.items():
        (generated / filename).write_text(json.dumps(value, indent=2) + "\n")
    git.close()


if __name__ == "__main__":
    main()
