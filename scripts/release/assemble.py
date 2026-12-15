"""Assemble all six dry-run releases; this module has no publication operation."""

import argparse
import json
from pathlib import Path
import shutil

from scripts.release.common import ROOT, inventory, sha, tracked, write
from scripts.release.distributions import distribution
from scripts.release.metadata import snapshot, unchanged_package_sources
from scripts.release.native import python_artifacts, rust_artifacts
from scripts.release.other import axon_artifacts, r_artifacts

LANGUAGES = ("python", "rust", "r", "axon", "sql", "cdl")


def assemble(args) -> None:
    out = args.out.resolve()
    if out.is_relative_to(ROOT):
        raise ValueError("Release output must be outside the checkout")
    out.mkdir(parents=True, exist_ok=True)
    current = snapshot(ROOT)
    manifest = out / "release.json"
    if manifest.exists():
        saved = json.loads(manifest.read_text())
        if (
            saved["sourceFiles"] != current["sourceFiles"]
            or saved["versions"] != current["versions"]
        ):
            raise ValueError("Cannot resume release after source changes; use a new output")
    else:
        write(
            manifest,
            {
                **current,
                "dryRun": True,
                "publicationPerformed": False,
                "requestedRef": args.ref,
                "externalPrerequisites": [
                    "approved namespace reservation",
                    "registry credentials/permissions",
                    "PyPI trusted-publisher and protected release environment setup",
                    "r-universe registration",
                    "same-commit portal acceptance for release",
                    "explicit owner authorization for tag/publication",
                ],
            },
        )
    dist = out / "artifacts"
    dist.mkdir(exist_ok=True)
    for language in args.packages.split(","):
        if language not in LANGUAGES:
            raise ValueError(f"Unknown release package: {language}")
        receipt = out / f"{language}.json"
        if receipt.exists():
            continue
        if args.reuse_bundle and language != "rust":
            from scripts.release.verify import verify

            prior = args.reuse_bundle.resolve()
            verify(prior / "artifacts")
            old = json.loads((prior / "release.json").read_text())
            if (
                old["corpusDigest"] != current["corpusDigest"]
                or old["implementationDigests"][language]
                != current["implementationDigests"][language]
            ):
                raise ValueError(f"Prior bundle has stale {language} implementation")
            unchanged_package_sources(old, current, language)
            notice_files = tracked(ROOT, "LICENSE", "licenses", "docs/THIRD_PARTY_NOTICES.md")
            notice_files += [
                p for p in tracked(ROOT, "packages") if p.name in {"LICENSE", "NOTICE"}
            ]
            if json.loads((prior / "artifacts/notice-sources.json").read_text()) != inventory(
                ROOT, notice_files
            ):
                raise ValueError("Prior bundle notices differ from current source")
            previous = json.loads((prior / f"{language}.json").read_text())
            if language == "python":
                from scripts.release.python_guard import source_proof

                proof = source_proof(
                    ROOT,
                    next((prior / "artifacts").glob("*.whl")),
                    next((prior / "artifacts").glob("open_building_analytics-*.tar.gz")),
                    out / "retained-python-current-source-reference",
                )
                write(out / "retained-python-complete-source-proof.json", proof)
            for name, digest in previous["artifacts"].items():
                source = prior / "artifacts" / name
                if sha(source) != digest:
                    raise ValueError("Prior bundle artifact changed")
                shutil.copy2(source, dist / name)
            evidence = out / "retained" / language
            evidence.mkdir(parents=True)
            source_stage = prior / previous["verification"]
            for name in ("logs", "evidence"):
                if (source_stage / name).exists():
                    shutil.copytree(source_stage / name, evidence / name)
            write(
                receipt,
                {
                    **previous,
                    "verification": str(evidence.relative_to(out)),
                    "priorBundle": str(prior),
                    "priorManifestSha256": sha(prior / "release.json"),
                },
            )
            continue
        attempts = out / "work" / language
        attempts.mkdir(parents=True, exist_ok=True)
        stage = attempts / f"attempt-{len(list(attempts.iterdir())) + 1}"
        stage.mkdir()
        shutil.copy2(manifest, stage / "release.json")
        try:
            if language == "python":
                artifacts = python_artifacts(stage, args.reuse_python)
            elif language == "rust":
                artifacts = rust_artifacts(stage, args.reuse_rust)
            elif language == "r":
                artifacts = r_artifacts(stage, args.r_image)
            elif language == "axon":
                artifacts = axon_artifacts(stage, args.axon_runtime)
            else:
                artifacts = distribution(language, stage)
        except Exception:
            import traceback

            write(
                stage / "failure.json",
                {
                    "traceback": traceback.format_exc(),
                    "releaseToolSources": inventory(ROOT, tracked(ROOT, "scripts/release")),
                },
            )
            raise
        names = {}
        for artifact in artifacts:
            target = dist / artifact.name
            if target.exists():
                raise ValueError(f"Artifact collision: {target}")
            shutil.copy2(artifact, target)
            names[target.name] = sha(target)
        write(
            receipt,
            {
                "artifacts": names,
                "verification": str(stage.relative_to(out)),
                "nativeArtifactChecksPassed": True,
            },
        )
    if not all((out / f"{lang}.json").exists() for lang in LANGUAGES):
        print("Partial dry run retained; assemble remaining packages before final verification")
        return
    if snapshot(ROOT)["sourceFiles"] != current["sourceFiles"]:
        raise ValueError("Release changed protected source files")
    for name in ("conformance.json", "release.json"):
        source = ROOT / "web/public/conformance.json" if name == "conformance.json" else manifest
        shutil.copy2(source, dist / name)
    for language in LANGUAGES:
        shutil.copy2(out / f"{language}.json", dist / f"{language}-verification.json")
    from scripts.release.common import archive

    if not (dist / "conformance-reports.tar.gz").exists():
        archive(
            ROOT,
            tracked(ROOT, "conformance/results"),
            dist / "conformance-reports.tar.gz",
            "oba-conformance-reports",
        )
    notices = tracked(ROOT, "LICENSE", "licenses", "docs/THIRD_PARTY_NOTICES.md")
    notices += [p for p in tracked(ROOT, "packages") if p.name in {"LICENSE", "NOTICE"}]
    write(dist / "notice-sources.json", inventory(ROOT, notices))

    if not (dist / "licenses.tar.gz").exists():
        archive(ROOT, notices, dist / "licenses.tar.gz", "oba-release-notices")
    checksums = inventory(
        dist, [p for p in dist.iterdir() if p.is_file() and p.name != "SHA256SUMS"]
    )
    (dist / "SHA256SUMS").write_text(
        "".join(f"{value}  {key}\n" for key, value in checksums.items())
    )
    from scripts.release.verify import verify

    verify(dist)
    print(f"All six native dry-run distributions verified: {dist}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--ref", required=True, help="Recorded tag/ref; never created or pushed")
    parser.add_argument("--packages", default=",".join(LANGUAGES))
    parser.add_argument("--reuse-bundle", type=Path, help="Reuse unaffected exact native bundles")
    parser.add_argument("--reuse-python", type=Path)
    parser.add_argument("--reuse-rust", type=Path)
    parser.add_argument("--r-image", help="Existing pinned dependency image; inspect recorded")
    parser.add_argument("--axon-runtime", type=Path, help="Matching image-witness directory")
    assemble(parser.parse_args())


if __name__ == "__main__":
    main()
