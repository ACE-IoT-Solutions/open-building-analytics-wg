"""Actual public primary-CW profile producer; no injected evaluator or science projection."""

import hashlib
import platform
import subprocess
from pathlib import Path
from typing import Any

from conformance.unitary_fcu import loads
from conformance.condenser_water_protocol import (
    MANIFEST,
    PATHS,
    PROFILE,
    REGISTRY,
    RULES,
    capability,
    compare,
    membership,
    response_validators,
)
from scripts.minimum_oa.validate import checked


def authority_paths(root: Path) -> list[Path]:
    from conformance.condenser_water_protocol import SOURCE

    index = loads((root / SOURCE / "authority-index.json").read_bytes())
    paths = [root / row["path"] for row in index["files"]]
    paths += [
        root / name
        for name in (
            REGISTRY,
            MANIFEST,
            "conformance/condenser_water.py",
            "conformance/condenser_water_protocol.py",
            "conformance/condenser_water_matrix.py",
            "conformance/profiles.py",
            "conformance/profile_runner.py",
            "conformance/profile_matrix.py",
            "conformance/profile-results.schema.json",
            "conformance/build_matrix.py",
            "spec/profile-membership-v3.schema.json",
            "spec/profile-capability-v3.schema.json",
            "packages/rust/crates/oba-cli/src/condenser_water.rs",
            "packages/rust/crates/oba-cli/src/main.rs",
            "Cargo.lock",
        )
    ]
    for rule in RULES:
        paths.append(root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml")
    for module in (
        "packages/python/src/open_building_analytics/condenser_water",
        "packages/python/src/open_building_analytics/_cw3_primary_candidate",
        "packages/rust/crates/oba-rules/src/condenser_water",
        "packages/rust/crates/oba-rules/src/cw3_primary_candidate",
    ):
        paths += [p for p in (root / module).rglob("*") if p.suffix in {".py", ".rs", ".json"}]
    return sorted(set(paths))


def profile_digest(root: Path, language: str) -> str:
    from conformance.provenance import corpus_digest

    if language not in PATHS:
        raise ValueError("Unsupported CW primary profile language")
    membership(root)
    digest = hashlib.sha256(b"oba-profile-corpus-v1\0")
    digest.update(PROFILE.encode() + b"\0" + language.encode() + b"\0")
    digest.update(corpus_digest(root, language).encode() + b"\0")
    for path in authority_paths(root):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def strict_response(raw: bytes) -> Any:
    """Duplicate/constant/UTF8 admission, preserving JSON numeric kinds and -0."""
    return loads(raw.decode("utf-8", errors="strict"))


def _python_evaluate(rule_id: str, raw: bytes) -> dict[str, Any]:
    from open_building_analytics.condenser_water import evaluate_exact, CondenserWaterError

    try:
        return evaluate_exact(rule_id, raw)
    except CondenserWaterError as error:
        return error.wire(rule_id)


def run(
    root: Path, language: str, *, rust_cli: Path | None = None
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Evaluate pinned bytes only via real availability-gated public native entrypoints."""
    manifest, reference = membership(root)
    for rule in RULES:
        card = loads(
            (root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml").read_bytes()
        )
        capability(root, card, language, reference)
    if language == "python":
        from open_building_analytics import __version__
        from open_building_analytics.condenser_water import preflight

        for rule in RULES:
            preflight(rule)
        implementation, runtime = __version__, platform.python_version()
    else:
        if rust_cli is None:
            raise ValueError("CW primary Rust profile requires an actual built CLI")
        proc = subprocess.run([str(rust_cli), "profile-metadata"], capture_output=True, check=True)
        versions = strict_response(proc.stdout)
        implementation, runtime = versions["implementationVersion"], versions["runtimeVersion"]
    if any(type(value) is not str or not value for value in (implementation, runtime)):
        raise ValueError("Native metadata must identify actual implementation/runtime versions")
    before = profile_digest(root, language)
    schemas = response_validators(root)
    results, diagnostics = [], []
    for case in manifest["cases"]:
        rule = case["ruleId"]
        raw = checked(root, case["request"], False)
        expected = checked(root, case["expected"])
        errors = []
        capture: dict[str, Any] = {"ruleId": rule, "caseId": case["caseId"]}
        if language == "python":
            actual = _python_evaluate(rule, raw)
        else:
            proc = subprocess.run(
                [
                    str(rust_cli),
                    "condenser-water",
                    "--rule",
                    rule,
                    "--request",
                    str(root / case["request"]["path"]),
                ],
                capture_output=True,
            )
            capture.update(
                stdout=proc.stdout.decode("utf-8", errors="strict"),
                stderr=proc.stderr.decode("utf-8", errors="strict"),
                exitCode=proc.returncode,
            )
            if len(proc.stdout.splitlines()) != 1:
                raise ValueError("CW primary public CLI must emit one complete envelope")
            actual = strict_response(proc.stdout)
            if proc.returncode != int(isinstance(actual, dict) and "error" in actual):
                errors.append("Native exit status differs from its success/refusal envelope")
        kind = "diagnostic" if isinstance(actual, dict) and "error" in actual else "response"
        errors += [
            "Native " + kind + " schema: " + error.message
            for error in schemas[kind].iter_errors(actual)
        ]
        errors += compare(actual, expected)
        capture["response"] = actual
        diagnostics.append(capture)
        results.append(
            dict(
                ruleId=rule,
                caseId=case["caseId"],
                level=2,
                **{"pass": not errors},
                differences=errors,
                implementationVersion=implementation,
                runtimeVersion=runtime,
            )
        )
    if profile_digest(root, language) != before:
        raise ValueError("CW primary source changed during execution")
    return dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=PROFILE,
        membershipManifest=reference,
        language=language,
        corpusDigest=before,
        results=results,
    ), diagnostics
