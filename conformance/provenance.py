"""Bind result evidence to the exact specification, cards and golden-vector corpus."""

import hashlib
import json
from pathlib import Path


def corpus_digest(root: Path, language: str | None = None) -> str:
    """Hash stable relative paths and bytes, excluding outputs and generated indexes.

    A partial --rules run still identifies the complete corpus but cannot verify unrun cases.
    Card revisions, expected outputs, source register or semantics changes invalidate old reports.
    """
    paths = list((root / "spec").rglob("*"))
    for card in (root / "rules").rglob("card.yaml"):
        paths.append(card)
        paths.extend((card.parent / "vectors").rglob("*"))
        paths.extend((card.parent / "native-vectors").rglob("*"))
    suffixes = {".py", ".sql", ".rs", ".R", ".r", ".axon", ".fan", ".xeto", ".mo", ".cxf", ".toml"}
    if language == "cdl":
        suffixes.update({".jsonld", ".json", ".lock"})
    excluded = {
        "target",
        "node_modules",
        "__pycache__",
        ".venv",
        "build",
        "dist",
        ".Rcheck",
        "pkg",
        "data",
    }
    paths.extend(
        root / name
        for name in [
            "conformance/provenance.py",
            "conformance/results.schema.json",
            "conformance/aircx.py",
            "conformance/economizer.py",
            "conformance/vpacc.py",
            "conformance/reset_trim.py",
        ]
        if (root / name).exists()
    )
    import runpy

    if (root / "spec/profiles/openfdd-schedule-runtime-pg17.12-source-v1").exists() or (
        root / "conformance/schedule_runtime.py"
    ).exists():
        shared = runpy.run_path(str(root / "conformance/schedule_runtime.py"))
        paths.extend(shared["authority_paths"](root))
    if (root / "conformance/unitary_fcu.py").exists():
        shared = runpy.run_path(str(root / "conformance/unitary_fcu.py"))
        paths.extend(shared["authority_paths"](root))
    # Full rich hand expectations are independent inputs, separate from S/T-only legacy files.
    for name in ("vpacc-rich-hand-contracts", "vpacc-rich-supplement"):
        directory = root / "docs/evidence" / name / "_generated"
        if directory.is_dir():
            paths.extend(directory.rglob("*.json"))
    if language is not None:
        package = root / "packages" / language
        for path in package.rglob("*"):
            if (
                path.is_file()
                and path.suffix in suffixes
                and not excluded.intersection(path.relative_to(root).parts)
            ):
                paths.append(path)
        source_runtime = {
            "python": "src/open_building_analytics/openfdd_profile",
            "rust": "crates/oba-rules/src/openfdd_profile",
            "sql": "openfdd_profile",
            "r": "inst/openfdd-profile",
            "axon": "native/openfdd_profile",
        }.get(language)
        if source_runtime:
            # Reviewed runtime bindings/pins are inputs, not generated reports.
            names = {
                "sql": ("registry.json",),
                "r": ("bindings.json",),
                "axon": ("bindings.json",),
            }.get(language, ("bindings.json", "provenance.json"))
            for name in names:
                source_path = package / source_runtime / name
                if source_path.is_file():
                    paths.append(source_path)
            if language == "sql":
                paths.extend((package / source_runtime / "upstream").rglob("*.json"))
        screening_bindings = {
            "python": package / "src/open_building_analytics/source_screening/_bindings",
            "rust": package / "crates/oba-rules/src/source_screening/bindings",
            "r": package / "inst/source-screening",
        }.get(language)
        if screening_bindings is not None:
            paths.extend(screening_bindings.glob("*.json"))
        aircx_runtime = {
            "python": (
                package / "src/open_building_analytics/aircx",
                ("_condition_data.json", "_parameter_data.json"),
            ),
            "rust": (
                package / "crates/oba-rules/src/aircx/data",
                ("conditions.json", "binding.json", "defaults.json"),
            ),
        }.get(language)
        if aircx_runtime is not None:
            directory, names = aircx_runtime
            paths.extend(path for name in names if (path := directory / name).is_file())
        economizer_runtime = {
            "python": package / "src/open_building_analytics/economizer_screening",
            "rust": package / "crates/oba-rules/src/economizer_screening",
            "r": package / "inst/economizer",
        }.get(language)
        if economizer_runtime is not None:
            paths.extend(economizer_runtime.rglob("*.json"))
        schedule_runtime = {
            "python": package / "src/open_building_analytics/schedule_runtime",
            "rust": package / "crates/oba-rules/src/schedule_runtime",
            "r": package / "inst/schedule-reset",
        }.get(language)
        if schedule_runtime is not None:
            paths.extend(schedule_runtime.rglob("*.json"))
        if language == "r":
            snapshot = package / "conformance/_generated/source-profile-fixtures.json"
            if snapshot.is_file():
                paths.append(snapshot)
        fcu_runtime = {
            "python": package / "src/open_building_analytics/unitary_fcu",
            "rust": package / "crates/oba-rules/src/unitary_fcu",
        }.get(language)
        if fcu_runtime is not None:
            paths.extend(fcu_runtime.rglob("*.json"))
        if language == "rust":
            # Exact runtime metadata/registry/notices shipped in the standalone crate.
            paths.extend((package / "crates/oba-rules/bundle").rglob("*"))
        if language == "axon":
            apar_authority = root / "conformance/apar_axon_authority.py"
            if apar_authority.exists():
                shared = runpy.run_path(str(apar_authority))
                paths.extend(shared["authority_paths"](root))
            # Maintained runtime pins/bootstrap markers and hand input fixtures only.
            paths.extend(
                package / name
                for name in (
                    "container/runtime.json",
                    "container/Containerfile",
                    "fan.props",
                    "xeto.props",
                )
            )
            paths.extend((package / "tests/typed-ingress").rglob("*.json"))
        manifests = {
            "python": ["pyproject.toml", "uv.lock"],
            "sql": ["pyproject.toml", "uv.lock"],
            "rust": ["Cargo.toml", "Cargo.lock"],
        }.get(language, [])
        paths.extend(root / name for name in manifests if (root / name).exists())
    if language == "sql":
        # Twelve native source rules retain both family ABIs. Static JSON resources
        # and authenticated before/post witnesses are inputs; artifact/inspection/
        # report outputs are never fingerprinted and cannot form a digest cycle.
        if (root / "packages/sql/source_batch").is_dir():
            for name in (
                "schedule_runtime",
                "economizer",
                "reset_trim",
                "source_clock",
                "source_numeric",
                "source_transport",
            ):
                paths.extend((root / "packages/sql" / name).rglob("*.json"))
            source_proposal = root / "docs/plans/source-sql-admission-20261218/_generated"
            paths.append(source_proposal / "proposal.json")
            paths.extend((source_proposal / "before").rglob("card.yaml"))
            paths.extend((source_proposal / "after").rglob("card.yaml"))
            paths.extend(
                root / name
                for name in (
                    "scripts/schedule_runtime_metadata.py",
                    "scripts/reset_trim_metadata.py",
                    "scripts/economizer_metadata.py",
                    "scripts/economizer_custody.py",
                    "scripts/source_sql_custody.py",
                    "scripts/source_sql_schema.py",
                    "conformance/schedule_runtime.py",
                    "conformance/schedule_runtime_authority.json",
                    "conformance/reset_trim.py",
                    "conformance/economizer.py",
                )
            )
        aircx = root / "docs/evidence/aircx-sql-production-source-20261218/_generated"
        if (root / "packages/sql/aircx").is_dir():
            paths.extend(
                [
                    root / "scripts/aircx_sql_custody.py",
                    aircx / "cards-proposal.json",
                    aircx / "cases454.json",
                    aircx / "source-control-pins.json",
                ]
            )
            paths.extend((aircx / "card-before").rglob("card.yaml"))
            paths.extend((aircx / "card-proposed").rglob("card.yaml"))
            paths.extend(p for p in (root / "packages/r/inst/aircx").rglob("*") if p.is_file())
        vpacc = root / "docs/evidence/vpacc-sql-production-source-20261217/_generated"
        if (root / "packages/sql/vpacc").is_dir():
            paths.extend(
                [
                    root / "packages/sql/vpacc/registry.json",
                    root / "scripts/vpacc_sql_custody.py",
                    root
                    / "docs/evidence/vpacc-sql-native-20261217/_generated/authority-before.json",
                    vpacc / "cards-proposal.json",
                ]
            )
            paths.extend((vpacc / "card-before").rglob("card.yaml"))
            paths.extend((vpacc / "card-proposed").rglob("card.yaml"))
        # Installed native APAR uses these explicit JSON source inputs. The runtime
        # artifact manifest/report are outputs and must not create a digest cycle.
        apar = root / "docs/evidence/apar-sql-native-20261217/_generated"
        if (root / "packages/sql/apar").is_dir():
            paths.extend(
                [apar / "authority-before.json", apar / "integration-proposal/cards-proposal.json"]
            )
            paths.extend((apar / "integration-proposal/card-preimages").rglob("card.yaml"))
            paths.extend((apar / "integration-proposal/card-proposed").rglob("card.yaml"))
        # Fixed-six original source/compiler and copied codec metadata are runtime inputs,
        # including upstream data/ JSON that ordinary package scanning deliberately skips.
        screening = root / "packages/sql/source_screening"
        manifest = screening / "resources.json"
        if manifest.exists():
            paths.extend([manifest, screening / "codec-ledger.json"])
            paths.extend(screening / name for name in json.loads(manifest.read_bytes()))
            for folder in ["upstream", "codec", "bindings", "catalog"]:
                paths.extend(
                    p
                    for p in (screening / folder).rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts
                )
    digest = hashlib.sha256()
    for path in sorted({p for p in paths if p.is_file()}):
        if "__pycache__" in path.parts:
            continue
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()
