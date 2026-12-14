"""Catalog and result completeness checks; no diagnostic arithmetic."""

from collections import Counter
from packages.cdl.transport import InputError, read_json


def catalog(root):
    found = {}
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = read_json(path)
        identifier = card["id"]
        if identifier in found:
            raise InputError(
                "duplicate_card_id",
                "/rules/" + identifier,
                "Each catalog card ID must have one source file",
            )
        found[identifier] = (card, path.parent)
    return found


def case_sources(directory):
    found = set()
    for source in sorted(directory.glob("vectors/*/case.json")):
        definition = read_json(source)
        identifier = definition["id"]
        if identifier in found:
            raise InputError(
                "duplicate_case_id",
                "/vectors/" + identifier,
                "Each rule case ID must be unique",
            )
        found.add(identifier)
        yield source, definition


def identities(rows):
    result = []
    for row in rows:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(k), str) or not row[k] for k in ["ruleId", "caseId"]
        ):
            raise InputError("invalid_runtime_results", "/cases", "Malformed case identity")
        result.append((row["ruleId"], row["caseId"]))
    return result


def validate_results(bundle, result):
    def reject(message):
        raise InputError("invalid_runtime_results", "/cases", message)

    expected = identities(bundle)
    if len(set(expected)) != len(expected):
        reject("Requested case identities are duplicated")
    if not isinstance(result, dict) or not isinstance(result.get("cases"), list):
        reject("Runtime must return a cases array")
    if Counter(identities(result["cases"])) != Counter(expected):
        reject("Runtime cases must match every requested identity exactly once")
    for field in ["implementationVersion", "runtimeVersion"]:
        if not isinstance(result.get(field), str) or not result[field]:
            reject("Runtime version identity is absent")
    failed = unsupported = 0
    for row in result["cases"]:
        if "unsupported" in row:
            if not isinstance(row["unsupported"], str) or not row["unsupported"] or "pass" in row:
                reject("Malformed unsupported result")
            unsupported += 1
        else:
            differences = row.get("differences")
            if type(row.get("pass")) is not bool or not isinstance(differences, list):
                reject("Each evaluated result needs Boolean pass and a difference list")
            if not all(isinstance(d, str) for d in differences) or row["pass"] != (not differences):
                reject("Pass and differences contradict each other")
            failed += not row["pass"]
    if any(
        type(result.get(k)) is not int or result[k] != value
        for k, value in [("failed", failed), ("unsupported", unsupported)]
    ):
        reject("Runtime counters disagree with the complete result rows")
    return failed, unsupported
