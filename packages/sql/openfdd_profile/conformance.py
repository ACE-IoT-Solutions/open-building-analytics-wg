"""Read-only comparison against pre-native source fixtures; never write expectations."""

import fnmatch
import hashlib
import json
from pathlib import Path

from .api import evaluate, list_rules, verify_runtime, IMPORTED_SOURCES
from .source import registry
from .binding import validate_card
from .transport import ProfileError, read_csv

FIELDS = ("profileId", "raw", "confirmed", "summary", "sourceSummary")


def fixture_digest(root: Path) -> str:
    digest = hashlib.sha256()
    paths = list((root / "rules/openfdd").glob("*/vectors/*/*"))
    paths += list((root / "rules/openfdd").glob("*/card.yaml"))
    for path in sorted(paths):
        if path.is_file() and path.name in {"case.json", "input.csv", "expected.json", "card.yaml"}:
            digest.update(str(path.relative_to(root)).encode())
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


def run(root: Path, selectors: list[str] | None = None, dsn: str | None = None) -> dict:
    root = root.resolve()
    verify_runtime(root)
    before = fixture_digest(root)
    selectors = selectors or ["openfdd.*"]
    selected = [
        rule
        for rule in list_rules()
        if any(fnmatch.fnmatchcase(rule, pattern) for pattern in selectors)
    ]
    if not selected:
        raise ProfileError("unknown_rule", "Selector matches no source-profile rules")
    results, identities = [], set()
    for rule_id in selected:
        directory = root / "rules/openfdd" / rule_id.split(".")[-1]
        card = json.loads((directory / "card.yaml").read_text())
        profile = next(item for item in registry()["rules"] if item["cardId"] == rule_id)
        validate_card(card, profile)
        paths = sorted(
            (root / "rules/openfdd" / rule_id.split(".")[-1] / "vectors").glob("*/case.json")
        )
        if not paths:
            raise ProfileError("missing_cases", "Selected rule has no fixtures", rule_id)
        for path in paths:
            case = json.loads(path.read_text())
            identity = (rule_id, case["id"])
            if identity in identities:
                raise ProfileError("duplicate_case", "Duplicate claimed case ID", str(path))
            identities.add(identity)
            expected = json.loads((path.parent / "expected.json").read_text())
            params = dict(case.get("params", {}))
            if case.get("pollSeconds") is not None:
                if "pollSeconds" in params and params["pollSeconds"] != case["pollSeconds"]:
                    raise ProfileError(
                        "invalid_parameters", "Conflicting declared poll cadence", str(path)
                    )
                params["pollSeconds"] = case["pollSeconds"]
            clock, columns = read_csv(path.parent / "input.csv")
            try:
                actual = evaluate(rule_id, clock, columns, params, root=root, dsn=dsn)
                errors = [field for field in FIELDS if actual[field] != expected[field]]
                result = {
                    "ruleId": rule_id,
                    "caseId": case["id"],
                    "pass": not errors,
                    "errors": errors,
                    "actual": actual,
                }
            except ProfileError as error:
                result = {
                    "ruleId": rule_id,
                    "caseId": case["id"],
                    "pass": False,
                    "error": error.envelope(),
                }
            results.append(result)
    verify_runtime(root)
    if fixture_digest(root) != before:
        raise ProfileError("corpus_changed", "Source fixture bytes changed during conformance")
    return {
        "profileId": "openfdd-postgres-16b34032-v1",
        "language": "sql",
        "engine": "postgresql17",
        "scope": "Standalone source-profile target; canonical capabilities unchanged",
        "fixtureDigest": before,
        "runtimeDigest": hashlib.sha256(
            json.dumps(IMPORTED_SOURCES, sort_keys=True).encode()
        ).hexdigest(),
        "caseCount": len(results),
        "passed": sum(result["pass"] for result in results),
        "cases": results,
    }
