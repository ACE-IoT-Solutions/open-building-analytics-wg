"""Enforce the authored-source limit; preserve historical evidence without rewriting it."""

from pathlib import Path
import hashlib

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


# Generated0.7 metadata, including the exact two-role utility addition and closed
# aggregate schema branch. Their whole-document witnesses and foreign inverses are
# archived in docs/evidence/utility-si-canonical-integration-20261218/_generated.
# Exact reviewed bytes only; authored generators remain checked.
CW_METADATA = {
    "spec/rule-card.schema.json": "b77be9a0388de9e59f72de80f95ad9e4ca2b58225cd580dc2f0f34b1cc562b21",
    "spec/roles/oba-roles.json": "0c9e5aefe3cad878087a08b7d325fee79379d4f01cdd1803a75233bc33a26f56",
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


def main() -> int:
    failures = []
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
