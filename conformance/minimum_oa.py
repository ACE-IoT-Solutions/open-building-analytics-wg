"""Literal Level 1 aggregate profile; no row-series projection or science generation."""

import hashlib
import json
import platform
import subprocess
from typing import Any

from scripts.minimum_oa.constants import (
    AUTHORITY,
    MANIFEST,
    OUTPUT,
    PROFILE,
    PROFILE_PATHS,
    RULE,
)
from scripts.minimum_oa.identity import capability_identity, qualification
from scripts.minimum_oa.validate import checked, loads, validate

CARD = "rules/openfdd/oa-1/card.yaml"
NATIVE_SOURCE = "packages/rust/crates/oba-rules/src/minimum_oa/source/_generated"


def membership(root):
    """Validate real metadata and the same closed independent 101, including unavailable state."""
    validate(root)
    contract_body = (root / NATIVE_SOURCE / "contract.json").read_bytes()
    if hashlib.sha256(contract_body).hexdigest() != (
        "51e1f8acd143cd7ab28ca70c1865225ce89be05a57493dbc15328691077a752e"
    ):
        raise ValueError("OA native contract snapshot drift")
    contract = loads(contract_body)
    index = checked(
        root,
        {
            "path": NATIVE_SOURCE + "/authority-index.json",
            "sha256": contract["authorityIndexSha256"],
        },
    )
    if len(index["files"]) != 1251 or len({ref["path"] for ref in index["files"]}) != 1251:
        raise ValueError("OA native authority membership differs")
    for item in index["files"]:
        checked(root, item, False)
    definition = checked(
        root, {"path": NATIVE_SOURCE + "/definition.json", "sha256": contract["definitionSha256"]}
    )
    card = loads((root / CARD).read_bytes())

    def canonical(value):
        return json.dumps(value, sort_keys=True, allow_nan=False)

    if any(canonical(card.get(key)) != canonical(value) for key, value in definition.items()):
        raise ValueError("OA native semantic definition differs")
    registry = loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    reference = registry["profiles"][PROFILE]
    manifest = checked(root, reference)
    return manifest, reference


def capability(root, card, language, reference):
    if language not in PROFILE_PATHS:
        raise ValueError("Unsupported OA profile report language")
    if card != loads((root / CARD).read_bytes()) or card.get("id") != RULE:
        raise ValueError("OA profile requires its actual own physical card")
    if qualification(reference) != "qualified":
        raise ValueError("OA profile is metadata-only")
    record = card["implementations"][language]["profiles"][PROFILE]
    capability_identity(record, reference, language)
    if not (root / PROFILE_PATHS[language]).is_file():
        raise ValueError("Missing OA native implementation source")
    return record


def authority_paths(root):
    """Immutable source/hand inputs plus actual named runtime and producer code."""
    index = loads((root / NATIVE_SOURCE / "authority-index.json").read_bytes())
    paths = [root / ref["path"] for ref in index["files"]]
    paths += list((root / NATIVE_SOURCE).glob("*.json"))
    paths += [
        root / name
        for name in (
            CARD,
            MANIFEST,
            "spec/evaluation-profiles/registry.json",
            "conformance/minimum_oa.py",
            "conformance/profiles.py",
            "conformance/profile_runner.py",
            "conformance/profile_matrix.py",
            "conformance/build_matrix.py",
            "conformance/profile-results.schema.json",
            "scripts/minimum_oa/constants.py",
            "scripts/minimum_oa/identity.py",
            "scripts/minimum_oa/validate.py",
            "scripts/minimum_oa/authority_v2.py",
            "scripts/minimum_oa/authority_v3.py",
            "packages/rust/crates/oba-rules/src/oa1_candidate/tests.rs",
            "scripts/minimum_oa/card_checks.py",
            "scripts/minimum_oa/case_checks.py",
            "packages/rust/crates/oba-cli/src/minimum_oa.rs",
            "packages/rust/crates/oba-cli/src/main.rs",
        )
    ]
    for folder in (
        "packages/python/src/open_building_analytics/minimum_oa",
        "packages/rust/crates/oba-rules/src/minimum_oa",
    ):
        paths += [p for p in (root / folder).rglob("*") if p.suffix in {".py", ".rs", ".json"}]
    return sorted(set(paths))


def profile_digest(root, language):
    from conformance.provenance import corpus_digest

    if language not in PROFILE_PATHS:
        raise ValueError("Unsupported OA profile digest language")
    membership(root)
    digest = hashlib.sha256(b"oba-profile-corpus-v1\0")
    digest.update(PROFILE.encode() + b"\0" + language.encode() + b"\0")
    digest.update(corpus_digest(root, language).encode() + b"\0")
    for path in authority_paths(root):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def compare(actual, expected, path=""):
    """Complete exact JSON kinds/keys/values; decimal strings are never parsed as numbers."""
    if type(actual) is not type(expected):
        return [path + ": JSON kind differs"]
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            return [path + ": object keys differ"]
        return [
            difference
            for key in expected
            for difference in compare(
                actual[key], expected[key], path + "/" + key.replace("~", "~0").replace("/", "~1")
            )
        ]
    if isinstance(expected, list):
        if len(actual) != len(expected):
            return [path + ": array length differs"]
        return [
            difference
            for i, value in enumerate(expected)
            for difference in compare(actual[i], value, path + "/" + str(i))
        ]
    return [] if actual == expected else [path + ": exact value differs"]


def strict_response(raw):
    text = raw.decode("utf-8", errors="strict") if isinstance(raw, bytes) else raw
    return loads(text)


def _python_evaluate(raw):
    from open_building_analytics.minimum_oa import evaluate_exact
    from open_building_analytics.minimum_oa.errors import MinimumOaError

    try:
        return evaluate_exact(raw, rule_id=RULE)
    except MinimumOaError as error:
        return error.envelope()


def run(root, language, *, rust_cli=None):
    """Execute only actual public APIs; test evaluators cannot supply OA profile outcomes."""
    manifest, reference = membership(root)
    card = loads((root / CARD).read_bytes())
    capability(root, card, language, reference)
    if language == "python":
        from open_building_analytics import __version__
        from open_building_analytics.minimum_oa.public import preflight

        preflight(RULE)
        implementation, runtime = __version__, platform.python_version()
    else:
        if rust_cli is None:
            raise ValueError("OA Rust profile requires an actual built CLI")
        version = subprocess.run(
            [str(rust_cli), "profile-metadata"], capture_output=True, check=True
        )
        versions = strict_response(version.stdout)
        implementation, runtime = versions["implementationVersion"], versions["runtimeVersion"]
    if any(type(value) is not str or not value for value in (implementation, runtime)):
        raise ValueError("Native metadata must identify actual implementation/runtime versions")
    before = profile_digest(root, language)
    results, diagnostics = [], []
    for row in manifest["cases"]:
        # Bytes are checked and passed unchanged. Pretty-printed JSON is not JSONL.
        raw = checked(root, row["request"], False)
        expected = checked(root, row["expected"])
        errors = []
        capture = {"ruleId": RULE, "caseId": row["caseId"]}
        if language == "python":
            actual = _python_evaluate(raw)
        else:
            command = [
                str(rust_cli),
                "minimum-oa",
                "--rule",
                RULE,
                "--request",
                str(root / row["request"]["path"]),
            ]
            proc = subprocess.run(command, capture_output=True)
            capture.update(
                stdout=proc.stdout.decode("utf-8", errors="strict"),
                stderr=proc.stderr.decode("utf-8", errors="strict"),
                exitCode=proc.returncode,
            )
            if len(proc.stdout.splitlines()) != 1:
                raise ValueError("OA native route produced no single complete envelope")
            actual = strict_response(proc.stdout)
            if proc.returncode != int(isinstance(actual, dict) and "error" in actual):
                errors.append("Native exit status differs from its success/refusal envelope")
        errors += compare(actual, expected)
        capture["response"] = actual
        diagnostics.append(capture)
        results.append(
            dict(
                ruleId=RULE,
                caseId=row["caseId"],
                level=1,
                **{"pass": not errors},
                differences=errors,
                implementationVersion=implementation,
                runtimeVersion=runtime,
            )
        )
    if profile_digest(root, language) != before:
        raise ValueError("OA profile inputs or native source changed during execution")
    return dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=PROFILE,
        membershipManifest=reference,
        language=language,
        corpusDigest=before,
        results=results,
    ), diagnostics


def profile_cells(root, card, reports) -> dict[str, Any]:
    """Aggregate Level 1 evidence never changes global cells or another profile."""
    import jsonschema
    from conformance.profiles import validate_report

    failures = (ValueError, KeyError, TypeError, OSError, jsonschema.ValidationError)
    problem, manifest, reference = None, None, None
    try:
        manifest, reference = membership(root)
    except failures as error:
        problem = str(error)
    required = (
        set()
        if manifest is None
        else {row["caseId"] for row in manifest["cases"] if row["ruleId"] == RULE}
    )
    cells = {}
    for language in ("python", "rust", "sql", "r", "axon", "cdl"):
        record = card.get("implementations", {}).get(language, {}).get("profiles", {}).get(PROFILE)
        declared = (
            isinstance(record, dict)
            and type(record.get("status")) is str
            and record["status"] in {"implemented", "verified"}
        )
        cell = dict(
            status="failing" if declared else "not implemented",
            casesRequired=len(required),
            casesPassed=0,
            reason="Aggregate Level 1 profile is unavailable.",
            reports=[],
        )
        if language not in PROFILE_PATHS:
            # Unsupported languages cannot acquire this profile from a report.
            cell["status"] = "not implemented"
            cells[language] = cell
            continue
        try:
            if problem is not None:
                raise ValueError(problem)
            capability(root, card, language, reference)
            if len(required) != 101:
                raise ValueError("OA card has no complete nonempty 101-case subset")
            evidence = [
                report
                for report in reports
                if report.get("evaluationProfile") == PROFILE and report.get("language") == language
            ]
            if not evidence:
                raise ValueError("OA profile has no result report")
            for report in evidence:
                literal = {key: value for key, value in report.items() if not key.startswith("_")}
                if not validate_report(literal, root):
                    raise ValueError("Stale OA profile evidence")
                if any(
                    not row["pass"] or row["differences"] or row["level"] != 1
                    for row in report["results"]
                ):
                    raise ValueError("OA result failed or does not establish Level 1")
            cell.update(
                status="verified",
                casesPassed=101,
                reason="All101 complete source-aggregate/refusal envelopes match at Level1.",
                reports=[report.get("_path", "profile report") for report in evidence],
            )
        except failures as error:
            cell["reason"] = str(error)
            if str(error) == "Stale OA profile evidence":
                cell["status"] = "stale"
            elif str(error) == "OA profile has no result report":
                cell["status"] = "unverified"
        cells[language] = cell
    return {
        PROFILE: dict(
            authorityId=AUTHORITY, outputContractId=OUTPUT, conformanceLevel=1, languages=cells
        )
    }
