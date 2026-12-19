"""Enforce the authored-source limit; preserve historical evidence without rewriting it."""

from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {
    ".git",
    ".venv",
    "node_modules",
    "target",
    "dist",
    "__pycache__",
    ".claude-flow",
    ".hive-mind",
    ".pytest_cache",
    ".ruff_cache",
}
SUFFIXES = {
    ".py",
    ".rs",
    ".ts",
    ".vue",
    ".scss",
    ".md",
    ".yaml",
    ".yml",
    ".toml",
    ".sql",
    ".R",
    ".axon",
    ".fan",
    ".mo",
    ".xeto",
    ".js",
    ".mjs",
    ".sh",
    ".json",
}


def generated_szvav_public_literal(relative: Path) -> bool:
    """Exact generator destinations, not a general native-vector/source exemption."""
    parts = relative.parts
    if len(parts) not in {6, 7} or parts[:3] != ("web", "public", "vectors"):
        return False
    if parts[3] not in {f"g36.szvav.fc{i:02}" for i in range(2, 16)} or parts[4] != "native":
        return False
    return (len(parts) == 6 and parts[5] == "index.json") or (
        len(parts) == 7 and parts[6] in {"request.json", "expected.json", "authority.json"}
    )


# Exact shared generated metadata after the closed utility and Zone3 additions.
# Zone3 role/schema preimages, postimages and whole foreign inverses are retained in
# docs/evidence/zone-comfort-native-20261218/shared-inverse. Rust sync and the public
# role mirror receive these same bytes. Authored generators remain length-checked.
CW_METADATA = {
    "spec/rule-card.schema.json": "bb8a512626d5bd74cb021498158b8ae8b35d5d66b97080df1dd142efffc1378d",
    "spec/roles/oba-roles.json": "cf3ea6b7063f6ec4203de413a2cf06654266f2c5263dbea9028ef939a0505aac",
}


def generated_cw_metadata(path: Path, relative: Path) -> bool:
    prefix = "packages/rust/crates/oba-rules/bundle/"
    name = relative.as_posix()
    if name not in set(CW_METADATA) | {prefix + key for key in CW_METADATA} | {
        "web/public/roles.json"
    }:
        return False
    canonical = (
        "spec/roles/oba-roles.json"
        if name == "web/public/roles.json"
        else name.removeprefix(prefix)
    )
    return (
        path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == CW_METADATA[canonical]
    )


ZONE_LITERAL_REGISTRY = (
    "docs/evidence/zone-comfort-native-20261218/_generated/file-length-literals.json"
)
ZONE_LITERAL_REGISTRY_SHA = "567dea3d3d338c7ea5e400efe6e8cd4e7015b63ad5ae4a1bbfce050ff11d57fa"


def zone_literal_hashes() -> dict[str, str]:
    """Only the pinned serialized/witness files; source and generators stay checked."""
    body = (ROOT / ZONE_LITERAL_REGISTRY).read_bytes()
    if hashlib.sha256(body).hexdigest() != ZONE_LITERAL_REGISTRY_SHA:
        raise ValueError("Zone3 file-length literal registry changed")
    registry = json.loads(body)
    rows = registry["files"]
    result = {row["path"]: row["sha256"] for row in rows}
    if len(rows) != 39 or len(result) != 39:
        raise ValueError("Zone3 file-length literal membership differs")
    return result


def generated_zone_literal(path: Path, relative: Path, literals: dict[str, str]) -> bool:
    name = relative.as_posix()
    # Agent assets publish exact copies of the four pinned generated zone schemas/maps.
    # Unlisted paths or bytes still receive the ordinary authored-source limit.
    if name.startswith("web/public/spec/zone-comfort/v1/"):
        name = name.removeprefix("web/public/")
    expected = literals.get(name)
    return bool(
        expected and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == expected
    )


TERMINAL_LITERAL_REGISTRY = (
    "docs/plans/terminal-setback-native-integration-20261219/_generated/file-length-literals.json"
)
TERMINAL_LITERAL_REGISTRY_SHA = "fea575d9003a2125d48a65057ba0c8f62a55e2df49d8d3272d68bc4b6bb8d015"

# Preserve the incoming branch's upstream role data and machine-written archive
# inventory byte-for-byte. These exact files are data, not authored source.
SENSOR_LITERAL_FILES = {
    "packages/python/src/open_building_analytics/sensor_sweeps/_source/openfdd-roles.json": "45938c32adaaa019bdfe59f7c658985327c80f36be570426a00314a9437977f4",
    "docs/evidence/openfdd-sensor-reference-first-20261217/portable-MANIFEST.json": "5e8416f7efc87e88e11b23d2be7593d654fba2ae7afbc5dbb0b4c1f4f480c54f",
}


def terminal_literal_hashes() -> dict[str, str]:
    body = (ROOT / TERMINAL_LITERAL_REGISTRY).read_bytes()
    if hashlib.sha256(body).hexdigest() != TERMINAL_LITERAL_REGISTRY_SHA:
        raise ValueError("Terminal setback exact length registry changed")
    rows = json.loads(body)["files"]
    result = {row["path"]: row["sha256"] for row in rows}
    if len(rows) != 49 or len(result) != 49:
        raise ValueError("Terminal setback literal membership differs")
    return result


def main() -> int:
    failures = []
    try:
        zone_literals = zone_literal_hashes()
    except (OSError, ValueError, KeyError, TypeError) as error:
        failures.append(f"Zone3 pinned literal registry: {error}")
        zone_literals = {}
    try:
        terminal_literals = terminal_literal_hashes()
    except (OSError, ValueError, KeyError, TypeError) as error:
        failures.append(f"Terminal setback pinned literal registry: {error}")
        terminal_literals = {}
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED for part in relative.parts):
            continue
        # Historical documents are retained verbatim, not newly authored material.
        if relative.parts[:2] == ("docs", "legacy") or "_generated" in relative.parts:
            continue
        # Dependency locks, reports, generated portal bundles and pinned upstream sources are
        # machine generated or preserved verbatim; handwritten cards/schemas remain checked.
        if (
            path.name == "package-lock.json"
            or "generated" in relative.parts
            # Public matrix is the generated mirror of conformance/build_matrix.py reports.
            or relative.as_posix() == "web/public/conformance.json"
            # Literal generated profile report mirrors, published by agent_assets.py.
            # Keep these six exact destinations; authored cards and sources stay checked.
            or relative.as_posix()
            in {
                "web/public/conformance/profile-results/szvav-python.json",
                "web/public/conformance/profile-results/szvav-rust.json",
                "web/public/conformance/profile-results/oa1-python.json",
                "web/public/conformance/profile-results/oa1-rust.json",
                "web/public/conformance/profile-results/chw1-python.json",
                "web/public/conformance/profile-results/chw1-rust.json",
            }
            # Generated R card/source/function hashes; sync-cards.R --check verifies it.
            # This exact manifest exemption leaves authored R and cards under the cap.
            or relative.as_posix() == "packages/r/inst/source-manifest.json"
            # Generated standalone-crate inventory; sync_rust_package.py checks every
            # authoritative byte copy. Authored cards and generator remain checked.
            or relative.as_posix() == "packages/rust/crates/oba-rules/bundle/manifest.json"
            # Native hand assertions are authored in short reviewed Python modules;
            # these JSON triples and their digest index mechanically expand full traces.
            # Keep prose, schemas and author scripts subject to the normal cap.
            or (
                relative.parts[:3] == ("docs", "unitary-native", "szvav-hand-cases")
                and path.name in {"request.json", "expected.json", "authority.json"}
            )
            or relative.as_posix() == "docs/unitary-native/szvav-hand-draft-manifest.json"
            # Literal additive copies of the pinned independent SZVAV hand v2 triples;
            # conformance.unitary_szvav.native_cases verifies byte identity to the source.
            or (
                relative.parts[:2] == ("rules", "g36.szvav")
                and "native-vectors" in relative.parts
                and path.name in {"request.json", "expected.json", "authority.json"}
            )
            # scripts/unitary_szvav_presentation.py publishes the same pinned literal
            # triples (native_cases verifies identity) and machine-written hash indexes.
            # Exact fourteen IDs/paths only; generators, prose and schemas stay checked.
            or generated_szvav_public_literal(relative)
            or generated_cw_metadata(path, relative)
            or generated_zone_literal(path, relative, zone_literals)
            or generated_zone_literal(path, relative, terminal_literals)
            or (
                relative.as_posix() in SENSOR_LITERAL_FILES
                and hashlib.sha256(path.read_bytes()).hexdigest()
                == SENSOR_LITERAL_FILES[relative.as_posix()]
            )
            # Byte-exact copy of this one 527-line independent CHW request. The
            # closed CHW validator pins it to the original public projection; the
            # Rust synchronizer checks the exact standalone mirror bytes.
            or relative.as_posix()
            in {
                "rules/openfdd/chw-1/native-vectors/null-empty-ordinary-all-resolved-null/request.json",
                "packages/rust/crates/oba-rules/bundle/rules/openfdd/chw-1/native-vectors/null-empty-ordinary-all-resolved-null/request.json",
                # Exact portal download; publication test verifies all198 bodies.
                "web/public/vectors/openfdd.chw-1/native/null-empty-ordinary-all-resolved-null/request.json",
            }
            # Generated101-case OA index; tested against every manifest reference.
            or relative.as_posix() == "web/public/minimum-oa/index.json"
            # Byte-exact runtime resource copies of the pinned generated definitions.
            or relative.as_posix()
            in {
                "packages/python/src/open_building_analytics/unitary_szvav/source/szvav-definitions.json",
                "packages/rust/crates/oba-rules/src/unitary_szvav/source/szvav-definitions.json",
            }
            # Machine catalog/indexes are generated by scripts/build_catalog.py.
            or relative.as_posix()
            in {
                # Generated file/sha256/byte inventory for the frozen FCU receipt archive;
                # preserving the full inventory does not exempt authored prose or source.
                "docs/evidence/unitary-fcu-opaque-owner-20261216/archive-manifest.json",
                "docs/evidence/unitary-fcu-production-sdk-20261216/archive-manifest.json",
                "docs/evidence/unitary-fcu-typed-output-20261216/archive-manifest.json",
                # Generated economizer custody/registry and preserved editorial preimage.
                "docs/evidence/openfdd-economizer-metadata-20261215/input-custody.json",
                "docs/evidence/openfdd-economizer-metadata-20261215/editorial-registry-before.json",
                "spec/profiles/openfdd-economizer-postgres-16b34032-v1/registry.json",
                # Byte-exact runtime copies of the reviewed generated six-rule registry.
                "packages/python/src/open_building_analytics/economizer_screening/_registry.json",
                "packages/rust/crates/oba-rules/src/economizer_screening/bindings/registry.json",
                # Byte-exact native SQL copy of that generated registry; handwritten
                # rule queries, orchestration and transport remain subject to the limit.
                "packages/sql/economizer/resources/registry.json",
                # Same byte-exact trusted registry copy; native admission and package
                # provenance verify its fixed digest before use. Handwritten R is checked.
                "packages/r/inst/economizer/registry.json",
                "web/public/spec/profiles/openfdd-economizer-postgres-16b34032-v1/registry.json",
                "web/public/rules.json",
                "web/public/catalog-assets.json",
                "web/public/capabilities.json",
                "web/public/catalog-provenance.json",
                # Generated merged declarations; handwritten Axon modules remain checked.
                "packages/axon/src/xeto/aceiot.oba/funcs.xeto",
                # Frozen machine-written metadata delta and actual conformance reports.
                "docs/evidence/r-source-admission/catalog-overlay.json",
                "docs/evidence/r-source-admission/current/r-public.json",
                "docs/evidence/r-source-admission/previous/r-public.json",
            }
            or relative.parts[:3]
            in {
                ("web", "public", "rules"),
                ("web", "public", "rule-vectors"),
                ("web", "public", "schemas"),
            }
            or relative.parts[:2]
            in {
                ("conformance", "results"),
                ("conformance", "profile-results"),
                ("conformance", "diagnostics"),
            }
            # Exact-commit 38-member source/renderer bundle; OBA wrappers remain checked.
            or relative.parts[:4] == ("packages", "sql", "openfdd_profile", "upstream")
            # Exact51-member MIT source/compiler snapshot; validated by its fixed manifest.
            or relative.parts[:4] == ("packages", "sql", "source_screening", "upstream")
            or relative.parts[:3] == ("spec", "roles", "upstream")
            # Exact CHW standalone mirror of the Git16b role witness (45938c32…);
            # authority pins and the Rust synchronizer verify every original byte.
            or relative.as_posix()
            == "packages/rust/crates/oba-rules/bundle/spec/roles/upstream/openfdd-roles.json"
            or relative.parts[:2] == ("spec", "ontologies")
            or relative.parts[:2] == ("web", "pkg")
            # AX runtime archives, extracted upstream distribution and local build witnesses.
            or relative.parts[:3] == ("packages", "axon", "build")
            # CDL generated artifacts, external tools and Cargo target are not authored source.
            or relative.parts[:3] in {("packages", "cdl", "build"), ("packages", "cdl", "target")}
            or relative.parts[:2] in {("web", "test-results"), ("web", "playwright-report")}
        ):
            continue
        if path.is_file() and path.suffix in SUFFIXES:
            count = len(path.read_text().splitlines())
            if count > 500:
                failures.append(f"{relative}: {count} lines (maximum 500)")
    print("\n".join(failures) if failures else "Authored files satisfy the 500-line limit.")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
