"""Literal Level 1 aggregate profile; no row-series projection or science generation."""

import hashlib
import platform
import subprocess
from typing import Any

from scripts.chilled_water.schema_migration import OUTPUT, PROFILE, RULE, PATHS as PROFILE_PATHS
from scripts.chilled_water.materialize import MANIFEST
from scripts.chilled_water.validate import validate
from scripts.minimum_oa.validate import checked, loads, validator

AUTHORITY = "oba-openfdd-chw-low-dt-hand-source-20261216"
CARD = "rules/openfdd/chw-1/card.yaml"
NATIVE_SOURCE = "packages/rust/crates/oba-rules/src/chilled_water/source/_generated"
QUALIFIED = {
    CARD: "f2b886673a7e5dccfbed77696aaa6b3dd0159aa6532509b70aa225db1bb38ff9",
    MANIFEST: "56d0625cc6448c98cac0935e96202590fa2ae25bc87a1521ce0e6e7ed9029440",
}


def membership(root):
    """Validate exact closed independent66, including the actual unavailable state."""
    validate(root)
    contract_body = (root / NATIVE_SOURCE / "contract.json").read_bytes()
    from scripts.chilled_water import authority_v4, authority_v6

    helpers = {authority_v4.CONTRACT_SHA: authority_v4, authority_v6.CONTRACT_SHA: authority_v6}
    helper = helpers.get(hashlib.sha256(contract_body).hexdigest())
    if helper is None:
        raise ValueError("CHW native contract snapshot drift")
    helper.source_tooling(root)
    contract = loads(contract_body)
    index = checked(
        root,
        {
            "path": NATIVE_SOURCE + "/authority-index.json",
            "sha256": contract["authorityIndexSha256"],
        },
    )
    if len(index["files"]) != 933 or len({ref["path"] for ref in index["files"]}) != 933:
        raise ValueError("CHW native authority membership differs")
    for item in index["files"]:
        checked(root, item, False)
    registry = loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    reference = registry["profiles"][PROFILE]
    manifest = checked(root, reference)
    if [row["caseId"] for row in manifest["cases"]] != contract["caseIds"]:
        raise ValueError("CHW closed membership identity differs")
    return manifest, reference


def capability(root, card, language, reference):
    if language not in PROFILE_PATHS:
        raise ValueError("Unsupported CHW profile report language")
    if card != loads((root / CARD).read_bytes()) or card.get("id") != RULE:
        raise ValueError("CHW profile requires its actual own physical card")
    if any(
        hashlib.sha256((root / name).read_bytes()).hexdigest() != digest
        for name, digest in QUALIFIED.items()
    ):
        raise ValueError("CHW profile is metadata-only or qualification bytes differ")
    if (
        reference != {"path": MANIFEST, "sha256": QUALIFIED[MANIFEST]}
        or loads((root / "spec/evaluation-profiles/registry.json").read_bytes())["profiles"].get(
            PROFILE
        )
        != reference
    ):
        raise ValueError("CHW own qualification reference differs")
    record = card["implementations"][language]["profiles"][PROFILE]
    if (
        record["status"] != "implemented"
        or record["path"] != PROFILE_PATHS[language]
        or record["membershipManifest"] != reference
    ):
        raise ValueError("CHW profile capability differs")
    if not (root / PROFILE_PATHS[language]).is_file():
        raise ValueError("Missing CHW native implementation source")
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
            "conformance/chilled_water.py",
            "conformance/profiles.py",
            "conformance/profile_runner.py",
            "conformance/profile_matrix.py",
            "conformance/build_matrix.py",
            "conformance/profile-results.schema.json",
            "scripts/chilled_water/schema_migration.py",
            "scripts/chilled_water/materialize.py",
            "scripts/chilled_water/validate.py",
            "scripts/chilled_water/prepare_resources.py",
            "scripts/chilled_water/authority_v3.py",
            "scripts/chilled_water/authority_v4.py",
            "scripts/chilled_water/authority_v6.py",
            "packages/rust/crates/oba-rules/src/chw1_candidate/tests.rs",
            "scripts/chilled_water/recut.py",
            "scripts/chilled_water/historical_fixture.py",
            "packages/rust/crates/oba-cli/src/chilled_water.rs",
            "packages/rust/crates/oba-cli/src/main.rs",
        )
    ]
    for folder in (
        "packages/python/src/open_building_analytics/chilled_water",
        "packages/rust/crates/oba-rules/src/chilled_water",
    ):
        paths += [p for p in (root / folder).rglob("*") if p.suffix in {".py", ".rs", ".json"}]
    return sorted(set(paths))


def profile_digest(root, language):
    from conformance.provenance import corpus_digest

    if language not in PROFILE_PATHS:
        raise ValueError("Unsupported CHW profile digest language")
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


def response_validators(root):
    """Actual successes and source refusals use their respective registered schemas."""
    return {
        kind: validator("chw-low-delta/v1/" + kind + ".schema.json", root)
        for kind in ("response", "diagnostic")
    }


def response_differences(actual, schemas):
    kind = "diagnostic" if isinstance(actual, dict) and "error" in actual else "response"
    return [
        "Native " + kind + " schema: " + error.message
        for error in schemas[kind].iter_errors(actual)
    ]


def _python_evaluate(raw):
    from open_building_analytics.chilled_water import evaluate_exact
    from open_building_analytics.chilled_water.errors import ChilledWaterError

    try:
        return evaluate_exact(RULE, raw)
    except ChilledWaterError as error:
        return error.envelope()


def run(root, language, *, rust_cli=None):
    """Execute only actual public APIs; test evaluators cannot supply CHW profile outcomes."""
    manifest, reference = membership(root)
    card = loads((root / CARD).read_bytes())
    capability(root, card, language, reference)
    if language == "python":
        from open_building_analytics import __version__
        from open_building_analytics.chilled_water import preflight

        preflight(RULE)
        implementation, runtime = __version__, platform.python_version()
    else:
        if rust_cli is None:
            raise ValueError("CHW Rust profile requires an actual built CLI")
        version = subprocess.run(
            [str(rust_cli), "profile-metadata"], capture_output=True, check=True
        )
        versions = strict_response(version.stdout)
        implementation, runtime = versions["implementationVersion"], versions["runtimeVersion"]
    if any(type(value) is not str or not value for value in (implementation, runtime)):
        raise ValueError("Native metadata must identify actual implementation/runtime versions")
    before = profile_digest(root, language)
    results, diagnostics = [], []
    schemas = response_validators(root)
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
                "chilled-water",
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
                raise ValueError("CHW native route produced no single complete envelope")
            actual = strict_response(proc.stdout)
            if proc.returncode != int(isinstance(actual, dict) and "error" in actual):
                errors.append("Native exit status differs from its success/refusal envelope")
        errors += response_differences(actual, schemas)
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
        raise ValueError("CHW profile inputs or native source changed during execution")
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
            if len(required) != 66:
                raise ValueError("CHW card has no complete nonempty 66-case subset")
            evidence = [
                report
                for report in reports
                if report.get("evaluationProfile") == PROFILE and report.get("language") == language
            ]
            if not evidence:
                raise ValueError("CHW profile has no result report")
            for report in evidence:
                literal = {key: value for key, value in report.items() if not key.startswith("_")}
                if not validate_report(literal, root):
                    raise ValueError("Stale CHW profile evidence")
                if any(
                    not row["pass"] or row["differences"] or row["level"] != 1
                    for row in report["results"]
                ):
                    raise ValueError("CHW result failed or does not establish Level 1")
            cell.update(
                status="verified",
                casesPassed=66,
                reason="All66 complete source-aggregate/refusal envelopes match at Level1.",
                reports=[report.get("_path", "profile report") for report in evidence],
            )
        except failures as error:
            cell["reason"] = str(error)
            if str(error) == "Stale CHW profile evidence":
                cell["status"] = "stale"
            elif str(error) == "CHW profile has no result report":
                cell["status"] = "unverified"
        cells[language] = cell
    return {
        PROFILE: dict(
            authorityId=AUTHORITY, outputContractId=OUTPUT, conformanceLevel=1, languages=cells
        )
    }
